// H-04 runtime scenario for the Go guidance (QP-PAR-U34): a crypto/tls server on
// 127.0.0.1 using the library defaults, or a hard-coded curve list when -override is set.
// Throwaway certificate files are passed in; nothing leaves the loopback interface.
// Prepared with AI assistance.
package main

import (
	"crypto/tls"
	"flag"
	"fmt"
	"log"
	"net"
	"os"
)

func main() {
	cert := flag.String("cert", "", "certificate PEM")
	key := flag.String("key", "", "private key PEM")
	override := flag.Bool("override", false, "hard-code CurvePreferences to X25519 only")
	flag.Parse()
	pair, err := tls.LoadX509KeyPair(*cert, *key)
	if err != nil {
		log.Fatal(err)
	}
	cfg := &tls.Config{Certificates: []tls.Certificate{pair}}
	if *override {
		cfg.CurvePreferences = []tls.CurveID{tls.X25519}
	}
	ln, err := tls.Listen("tcp", "127.0.0.1:0", cfg)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(ln.Addr().(*net.TCPAddr).Port)
	os.Stdout.Sync()
	for {
		c, err := ln.Accept()
		if err != nil {
			continue
		}
		go func(c net.Conn) {
			defer c.Close()
			_ = c.(*tls.Conn).Handshake()
		}(c)
	}
}
