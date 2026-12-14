// H-04 runtime scenario for the JVM guidance (QP-PAR-U37). Test fixture only, not a product.
// Run as a single-file source program: java PqScenario.java. Prints JSON describing which
// built-in post-quantum features this JDK has. Uses only the JDK; no network, no files.
// Prepared with AI assistance.
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.Signature;
import java.util.Arrays;

public class PqScenario {
    public static void main(String[] args) throws Exception {
        int feature = Runtime.version().feature();
        String kem = mlKem();
        String dsa = mlDsa();
        System.out.println("{\"feature\":" + feature + ",\"vendor\":\"" + System.getProperty("java.vendor").replace("\"", "")
                + "\",\"ml_kem\":" + kem + ",\"ml_dsa\":" + dsa + "}");
    }

    static String mlKem() {
        try {
            KeyPairGenerator g = KeyPairGenerator.getInstance("ML-KEM-768");
            KeyPair kp = g.generateKeyPair();
            // javax.crypto.KEM is in JDK 21 (JEP 452); ML-KEM implementations arrive in JDK 24 (JEP 496).
            javax.crypto.KEM kem = javax.crypto.KEM.getInstance("ML-KEM");
            javax.crypto.KEM.Encapsulator encapsulator = kem.newEncapsulator(kp.getPublic());
            javax.crypto.KEM.Encapsulated enc = encapsulator.encapsulate();
            javax.crypto.SecretKey sender = enc.key();
            byte[] ct = enc.encapsulation();
            javax.crypto.SecretKey receiver = kem.newDecapsulator(kp.getPrivate()).decapsulate(ct);
            return "{\"available\":true,\"provider\":\"" + encapsulator.providerName() + "\",\"ciphertext_bytes\":" + ct.length
                    + ",\"shared_secret_bytes\":" + sender.getEncoded().length
                    + ",\"secrets_match\":" + Arrays.equals(sender.getEncoded(), receiver.getEncoded()) + "}";
        } catch (java.security.NoSuchAlgorithmException e) {
            return "{\"available\":false,\"reason\":\"NoSuchAlgorithmException\"}";
        } catch (Exception e) {
            return "{\"available\":false,\"reason\":\"" + e.getClass().getSimpleName() + ": " + String.valueOf(e.getMessage()).replace("\"", "'") + "\"}";
        }
    }

    static String mlDsa() {
        try {
            KeyPairGenerator g = KeyPairGenerator.getInstance("ML-DSA-65");
            KeyPair kp = g.generateKeyPair();
            byte[] msg = "quantum preflight scenario".getBytes(java.nio.charset.StandardCharsets.UTF_8);
            Signature s = Signature.getInstance("ML-DSA");
            s.initSign(kp.getPrivate());
            s.update(msg);
            byte[] sig = s.sign();
            s.initVerify(kp.getPublic());
            s.update(msg);
            boolean ok = s.verify(sig);
            byte[] tampered = msg.clone();
            tampered[0] ^= 1;
            s.initVerify(kp.getPublic());
            s.update(tampered);
            boolean bad = s.verify(sig);
            return "{\"available\":true,\"provider\":\"" + s.getProvider().getName() + "\",\"signature_bytes\":" + sig.length
                    + ",\"verified\":" + ok + ",\"tampered_verified\":" + bad + "}";
        } catch (java.security.NoSuchAlgorithmException e) {
            return "{\"available\":false,\"reason\":\"NoSuchAlgorithmException\"}";
        } catch (Exception e) {
            return "{\"available\":false,\"reason\":\"" + e.getClass().getSimpleName() + "\"}";
        }
    }
}
