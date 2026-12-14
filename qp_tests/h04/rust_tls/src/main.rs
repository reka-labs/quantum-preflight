//! H-04 runtime scenario for the Rust guidance (QP-PAR-U39). Test fixture only, not a product.
//!
//! `qp-rust-tls serve --cert C --key K --provider aws-lc-rs|ring [--classical-only]` serves TLS on
//! 127.0.0.1 (port printed on stdout) and completes handshakes; nothing else is read or written.
//! `qp-rust-tls kem` runs an ML-KEM-768 round trip with aws-lc-rs and prints JSON.
//! Prepared with AI assistance.
use std::io::Write;
use std::net::TcpListener;
use std::sync::Arc;

use rustls::pki_types::pem::PemObject;
use rustls::pki_types::{CertificateDer, PrivateKeyDer};

fn arg(args: &[String], name: &str) -> Option<String> {
    args.iter().position(|a| a == name).and_then(|i| args.get(i + 1).cloned())
}

fn kem() {
    use aws_lc_rs::kem::{DecapsulationKey, ML_KEM_768};
    let dk = DecapsulationKey::generate(&ML_KEM_768).expect("generate");
    let ek = dk.encapsulation_key().expect("encapsulation key");
    let (ct, ss_sender) = ek.encapsulate().expect("encapsulate");
    let ss_receiver = dk.decapsulate(ct.as_ref().into()).expect("decapsulate");
    let same = ss_sender.as_ref() == ss_receiver.as_ref();
    println!(
        "{{\"algorithm\":\"ML-KEM-768\",\"ciphertext_bytes\":{},\"shared_secret_bytes\":{},\"secrets_match\":{}}}",
        ct.as_ref().len(),
        ss_sender.as_ref().len(),
        same
    );
}

fn serve(args: &[String]) {
    let cert = arg(args, "--cert").expect("--cert");
    let key = arg(args, "--key").expect("--key");
    let mut provider = match arg(args, "--provider").as_deref() {
        #[allow(deprecated)] // rustls: the ring provider has no post-quantum support, which this scenario shows
        Some("ring") => rustls::crypto::ring::default_provider(),
        _ => rustls::crypto::aws_lc_rs::default_provider(),
    };
    if args.iter().any(|a| a == "--classical-only") {
        // An explicit kx_groups list without the hybrid group, as the guidance warns against.
        provider.kx_groups = provider
            .kx_groups
            .iter()
            .copied()
            .filter(|g| !format!("{:?}", g.name()).contains("MLKEM"))
            .collect();
    }
    let groups: Vec<String> = provider.kx_groups.iter().map(|g| format!("{:?}", g.name())).collect();
    eprintln!("kx_groups: {}", groups.join(","));
    let certs: Vec<CertificateDer<'static>> =
        CertificateDer::pem_file_iter(&cert).expect("cert file").map(|c| c.expect("cert")).collect();
    let key = PrivateKeyDer::from_pem_file(&key).expect("key file");
    let config = rustls::ServerConfig::builder_with_provider(Arc::new(provider))
        .with_safe_default_protocol_versions()
        .expect("versions")
        .with_no_client_auth()
        .with_single_cert(certs, key)
        .expect("certificate");
    let config = Arc::new(config);
    let listener = TcpListener::bind("127.0.0.1:0").expect("bind");
    println!("{}", listener.local_addr().unwrap().port());
    std::io::stdout().flush().unwrap();
    for stream in listener.incoming() {
        let Ok(mut sock) = stream else { continue };
        let config = config.clone();
        std::thread::spawn(move || {
            let Ok(mut conn) = rustls::ServerConnection::new(config) else { return };
            while conn.is_handshaking() {
                if conn.complete_io(&mut sock).is_err() {
                    return;
                }
            }
            if let Some(g) = conn.negotiated_key_exchange_group() {
                eprintln!("negotiated: {:?}", g.name());
            }
            let mut tls = rustls::Stream::new(&mut conn, &mut sock);
            let _ = tls.write_all(b"HTTP/1.0 200 OK\r\n\r\nok\n");
            conn.send_close_notify();
            let _ = conn.complete_io(&mut sock);
        });
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    match args.get(1).map(String::as_str) {
        Some("kem") => kem(),
        Some("serve") => serve(&args),
        _ => {
            eprintln!("usage: qp-rust-tls serve --cert C --key K [--provider aws-lc-rs|ring] [--classical-only] | kem");
            std::process::exit(2);
        }
    }
}
