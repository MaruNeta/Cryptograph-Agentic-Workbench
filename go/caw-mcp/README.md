# Go MCP server and CLI

`go/caw-mcp` is a standard-library-only Go implementation of:

- an MCP/JSON-RPC 2.0 stdio server (`tools/list`, `tools/call`);
- deterministic tools: `index_of_coincidence`, `factor_modulus`, `wiener_attack`,
  `inventory_crypto_algorithms`;
- a small CLI (`go run . cli ...`) for RSA audits and a PQC inventory probe.

## Build/test

```bash
cd go/caw-mcp
gofmt -w .
go test ./...
go build ./...
```

## Run MCP

```bash
go run . mcp <<'JSON'
{"jsonrpc":"2.0","id":1,"method":"initialize"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"factor_modulus","arguments":{"n":"3233"}}}
JSON
```

Each `tools/call` returns MCP content containing a JSON text envelope
(`{"ok":true,...}`).

## Run CLI

```bash
go run . cli audit-rsa --n 3233 --e 17 --c 2790
go run . cli analyze-cipher --text "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
go run . cli pqc-probe --path ../../examples/sample-service
```

The RSA CLI factors, recovers a private exponent from factors or Wiener, and
decrypts when the modulus and exponent are consistent. The PQC probe inventories
algorithm identifiers and reports a simple post-quantum ratio (not the full
weighted Python score).

## Notes/limits

- Big integers are used for RSA parameters, but factoring is still bounded and
  only practical for small/test moduli.
- The Go inventory is a static text scanner with a smaller pattern set than the
  Python implementation.
- This is a laboratory/CTF aid, not an attack tool for production systems.