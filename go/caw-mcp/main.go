// Command caw-mcp is a small MCP/JSON-RPC server and CLI for deterministic
// cryptographic checks. It is deliberately dependency-free (standard library).
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"math/big"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
)

type params = map[string]interface{}

type toolSchema struct {
	Name        string      `json:"name"`
	Description string      `json:"description"`
	Input       interface{} `json:"input"`
	Output      interface{} `json:"output"`
}

var toolSchemas = []toolSchema{
	{
		Name:        "index_of_coincidence",
		Description: "Compute the normalized index of coincidence of text.",
		Input: map[string]interface{}{
			"type": "object",
			"properties": map[string]interface{}{
				"text": map[string]interface{}{"type": "string"},
				"alphabet": map[string]interface{}{
					"type": "string", "enum": []string{"upper", "lower"}, "default": "upper",
				},
			},
			"required": []string{"text"},
		},
		Output: map[string]interface{}{"type": "object"},
	},
	{
		Name:        "factor_modulus",
		Description: "Factor an integer with trial division and bounded Pollard rho (big.Int).",
		Input: map[string]interface{}{
			"type": "object",
			"properties": map[string]interface{}{
				"n":              map[string]interface{}{"type": "string"},
				"max_iterations": map[string]interface{}{"type": "integer", "default": 20000},
			},
			"required": []string{"n"},
		},
		Output: map[string]interface{}{"type": "object"},
	},
	{
		Name:        "wiener_attack",
		Description: "Recover a small RSA private exponent using continued fractions.",
		Input: map[string]interface{}{
			"type": "object",
			"properties": map[string]interface{}{
				"n": map[string]interface{}{"type": "string"},
				"e": map[string]interface{}{"type": "string"},
			},
			"required": []string{"n", "e"},
		},
		Output: map[string]interface{}{"type": "object"},
	},
	{
		Name:        "inventory_crypto_algorithms",
		Description: "Inventory algorithm identifiers in text files under a directory.",
		Input: map[string]interface{}{
			"type": "object",
			"properties": map[string]interface{}{
				"path": map[string]interface{}{"type": "string"},
			},
			"required": []string{"path"},
		},
		Output: map[string]interface{}{"type": "object"},
	},
}

func asString(v interface{}) (string, bool) {
	s, ok := v.(string)
	return s, ok
}

func asInt(v interface{}) (int, bool) {
	switch x := v.(type) {
	case float64:
		return int(x), true
	case int:
		return x, true
	case json.Number:
		n, err := x.Int64()
		return int(n), err == nil
	}
	return 0, false
}

func bigFrom(v interface{}) (*big.Int, bool) {
	s, ok := asString(v)
	if !ok {
		// JSON numbers may arrive as float64 for small values.
		if f, ok := v.(float64); ok {
			return new(big.Int).SetInt64(int64(f)), true
		}
		return nil, false
	}
	n, ok := new(big.Int).SetString(s, 10)
	return n, ok
}

func letters(text, alphabet string) string {
	upper := alphabet != "lower"
	var b strings.Builder
	for _, r := range text {
		if r >= 'A' && r <= 'Z' {
			b.WriteRune(r)
		} else if upper && r >= 'a' && r <= 'z' {
			b.WriteRune(r - 'a' + 'A')
		} else if !upper && r >= 'A' && r <= 'Z' {
			b.WriteRune(r - 'A' + 'a')
		}
	}
	return b.String()
}

func indexOfCoincidence(text, alphabet string) (float64, int) {
	s := letters(text, alphabet)
	n := len(s)
	if n < 2 {
		return 0, n
	}
	counts := make(map[rune]int)
	for _, r := range s {
		counts[r]++
	}
	num := 0
	for _, c := range counts {
		num += c * (c - 1)
	}
	return float64(num) / float64(n*(n-1)), n
}

func gcdBig(a, b *big.Int) *big.Int {
	return new(big.Int).GCD(nil, nil, a, b)
}

func absBig(a *big.Int) *big.Int {
	if a.Sign() < 0 {
		return new(big.Int).Neg(a)
	}
	return new(big.Int).Set(a)
}

var smallPrimes = []int64{2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97}

func isPrime(n *big.Int) bool {
	if n.Cmp(big.NewInt(2)) < 0 {
		return false
	}
	for _, p := range smallPrimes {
		if new(big.Int).Mod(n, big.NewInt(p)).Sign() == 0 {
			return n.Cmp(big.NewInt(p)) == 0
		}
	}
	// Miller-Rabin with a fixed set of bases; sufficient for the sizes used here.
	d := new(big.Int).Sub(n, big.NewInt(1))
	s := 0
	for new(big.Int).Mod(d, big.NewInt(2)).Sign() == 0 {
		s++
		d.Rsh(d, 1)
	}
	bases := []int64{2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37}
	for _, base := range bases {
		a := big.NewInt(base)
		if a.Cmp(n) >= 0 {
			continue
		}
		x := new(big.Int).Exp(a, d, n)
		if x.Cmp(big.NewInt(1)) == 0 || x.Cmp(new(big.Int).Sub(n, big.NewInt(1))) == 0 {
			continue
		}
		composite := true
		for i := 0; i < s-1; i++ {
			x = new(big.Int).Mul(x, x)
			x.Mod(x, n)
			if x.Cmp(new(big.Int).Sub(n, big.NewInt(1))) == 0 {
				composite = false
				break
			}
		}
		if composite {
			return false
		}
	}
	return true
}

func pollardRho(n *big.Int, maxIter int) *big.Int {
	if new(big.Int).Mod(n, big.NewInt(2)).Sign() == 0 {
		return big.NewInt(2)
	}
	if new(big.Int).Mod(n, big.NewInt(3)).Sign() == 0 {
		return big.NewInt(3)
	}
	for c := int64(1); c < 129; c++ {
		x := big.NewInt(2)
		y := big.NewInt(2)
		d := big.NewInt(1)
		cc := big.NewInt(c)
		iter := 0
		for d.Cmp(big.NewInt(1)) == 0 && iter < maxIter {
			x = new(big.Int).Mul(x, x)
			x.Add(x, cc)
			x.Mod(x, n)
			y = new(big.Int).Mul(y, y)
			y.Add(y, cc)
			y.Mod(y, n)
			y = new(big.Int).Mul(y, y)
			y.Add(y, cc)
			y.Mod(y, n)
			d = gcdBig(absBig(new(big.Int).Sub(x, y)), n)
			iter++
		}
		if d.Cmp(big.NewInt(1)) != 0 && d.Cmp(n) != 0 {
			return d
		}
	}
	return nil
}

func factorRecursive(n *big.Int, out *[]*big.Int, budget *int) {
	if n.Cmp(big.NewInt(1)) == 0 {
		return
	}
	if isPrime(n) {
		*out = append(*out, new(big.Int).Set(n))
		return
	}
	if *budget <= 0 {
		return
	}
	d := pollardRho(n, 100000)
	if d == nil || d.Cmp(n) == 0 {
		return
	}
	*budget--
	factorRecursive(d, out, budget)
	factorRecursive(new(big.Int).Quo(n, d), out, budget)
}

func factorModulus(n *big.Int, maxIterations int) ([]*big.Int, bool, *big.Int) {
	if n.Cmp(big.NewInt(2)) < 0 {
		return nil, false, n
	}
	factors := make([]*big.Int, 0)
	remaining := new(big.Int).Set(n)
	// Trial division by small primes.
	for _, p := range smallPrimes {
		pb := big.NewInt(p)
		for new(big.Int).Mod(remaining, pb).Sign() == 0 {
			factors = append(factors, pb)
			remaining.Quo(remaining, pb)
		}
	}
	budget := maxIterations
	if remaining.Cmp(big.NewInt(1)) != 0 {
		factorRecursive(remaining, &factors, &budget)
	}
	prod := big.NewInt(1)
	for _, f := range factors {
		prod.Mul(prod, f)
	}
	fully := prod.Cmp(n) == 0
	if !fully {
		return nil, false, new(big.Int).Quo(n, prod)
	}
	// Deduplicate while preserving multiplicity is unnecessary for a factor list;
	// sort numerically.
	sort.Slice(factors, func(i, j int) bool { return factors[i].Cmp(factors[j]) < 0 })
	return factors, true, big.NewInt(1)
}

func continuedFractionConvergents(e, n *big.Int) [][2]*big.Int {
	num := new(big.Int).Set(e)
	den := new(big.Int).Set(n)
	hPrev2, hPrev1 := big.NewInt(0), big.NewInt(1)
	kPrev2, kPrev1 := big.NewInt(1), big.NewInt(0)
	out := make([][2]*big.Int, 0)
	for den.Sign() != 0 {
		a := new(big.Int).Quo(num, den)
		h := new(big.Int).Mul(a, hPrev1)
		h.Add(h, hPrev2)
		k := new(big.Int).Mul(a, kPrev1)
		k.Add(k, kPrev2)
		out = append(out, [2]*big.Int{h, k})
		num, den = den, new(big.Int).Sub(num, new(big.Int).Mul(a, den))
		hPrev2, hPrev1 = hPrev1, h
		kPrev2, kPrev1 = kPrev1, k
	}
	return out
}

func wienerAttack(n, e *big.Int) (bool, *big.Int, *big.Int, *big.Int) {
	if n.Sign() <= 0 || e.Sign() <= 0 || e.Cmp(n) >= 0 {
		return false, nil, nil, nil
	}
	for _, cd := range continuedFractionConvergents(e, n) {
		k, d := cd[0], cd[1]
		if k.Sign() == 0 {
			continue
		}
		lhs := new(big.Int).Mul(e, d)
		lhs.Sub(lhs, big.NewInt(1))
		if new(big.Int).Mod(lhs, k).Sign() != 0 {
			continue
		}
		phi := new(big.Int).Quo(lhs, k)
		if phi.Sign() <= 0 {
			continue
		}
		s := new(big.Int).Add(n, big.NewInt(1))
		s.Sub(s, phi)
		disc := new(big.Int).Mul(s, s)
		disc.Sub(disc, new(big.Int).Mul(n, big.NewInt(4)))
		if disc.Sign() < 0 {
			continue
		}
		root := new(big.Int).Sqrt(disc)
		if new(big.Int).Mul(root, root).Cmp(disc) != 0 {
			continue
		}
		num := new(big.Int).Sub(s, root)
		if num.Bit(0) != 0 {
			continue
		}
		p := new(big.Int).Rsh(num, 1)
		if p.Cmp(big.NewInt(1)) <= 0 || new(big.Int).Mod(n, p).Sign() != 0 {
			continue
		}
		q := new(big.Int).Quo(n, p)
		if new(big.Int).Mul(p, q).Cmp(n) != 0 || !isPrime(p) || !isPrime(q) {
			continue
		}
		rel := new(big.Int).Mul(e, d)
		rel.Mod(rel, phi)
		if rel.Sign() != 1 {
			continue
		}
		return true, d, p, q
	}
	return false, nil, nil, nil
}

var algorithmPattern = regexp.MustCompile(`(?i)(ML-KEM-[0-9]+|ML-DSA-[0-9]+|SLH-DSA-[0-9]+|RSA-?[0-9]{1,6}|RSA|ECDSA|ECIES|Ed25519|X25519|AES-(?:128|192|256)|ChaCha20|SHA-256|SHA-512|MD5|SHA-1|DSA)`)

var codeExtensions = map[string]bool{
	".py": true, ".js": true, ".ts": true, ".tsx": true, ".go": true, ".rs": true,
	".c": true, ".h": true, ".cpp": true, ".hpp": true, ".java": true, ".json": true,
	".yaml": true, ".yml": true, ".toml": true, ".env": true,
}

func inventoryCryptoAlgorithms(root string) (map[string]interface{}, error) {
	info, err := os.Stat(root)
	if err != nil {
		return map[string]interface{}{"ok": false, "error": err.Error()}, err
	}
	var files []string
	if info.IsDir() {
		err := filepath.Walk(root, func(path string, info os.FileInfo, err error) error {
			if err != nil {
				return err
			}
			if info.IsDir() {
				name := info.Name()
				if name == ".git" || name == "node_modules" || name == "venv" || name == ".venv" || name == "dist" || name == "build" || name == "target" {
					return filepath.SkipDir
				}
				return nil
			}
			if codeExtensions[strings.ToLower(filepath.Ext(path))] {
				files = append(files, path)
			}
			return nil
		})
		if err != nil {
			return nil, err
		}
	} else {
		files = append(files, root)
	}
	entries := make([]interface{}, 0)
	seen := make(map[string]bool)
	for _, file := range files {
		data, err := os.ReadFile(file)
		if err != nil {
			continue
		}
		lines := strings.Split(string(data), "\n")
		rel, _ := filepath.Rel(root, file)
		for lineno, line := range lines {
			matches := algorithmPattern.FindAllStringSubmatchIndex(line, -1)
			for _, m := range matches {
				algorithm := line[m[0]:m[1]]
				// Avoid reporting DSA inside ML-DSA/SLH-DSA.
				if strings.EqualFold(algorithm, "DSA") {
					prefix := strings.ToLower(line[:m[0]])
					if strings.HasSuffix(prefix, "ml-") || strings.HasSuffix(prefix, "slh-") {
						continue
					}
				}
				key := fmt.Sprintf("%s:%d:%s", rel, lineno+1, algorithm)
				if seen[key] {
					continue
				}
				seen[key] = true
				entries = append(entries, map[string]interface{}{
					"file": rel, "line": lineno + 1, "algorithm": algorithm,
					"snippet": strings.TrimSpace(line),
				})
			}
		}
	}
	sort.Slice(entries, func(i, j int) bool {
		a, b := entries[i].(map[string]interface{}), entries[j].(map[string]interface{})
		if a["file"] != b["file"] {
			return a["file"].(string) < b["file"].(string)
		}
		return a["line"].(int) < b["line"].(int)
	})
	return map[string]interface{}{"ok": true, "path": root, "count": len(entries), "entries": entries}, nil
}

func runTool(name string, args params) (map[string]interface{}, bool) {
	switch name {
	case "index_of_coincidence":
		text, ok := asString(args["text"])
		if !ok {
			return map[string]interface{}{"ok": false, "error": "text is required"}, false
		}
		alphabet := "upper"
		if v, exists := args["alphabet"]; exists {
			if s, ok := asString(v); ok {
				alphabet = s
			}
		}
		value, length := indexOfCoincidence(text, alphabet)
		return map[string]interface{}{"ok": true, "index_of_coincidence": value, "length": length}, true
	case "factor_modulus":
		n, ok := bigFrom(args["n"])
		if !ok {
			return map[string]interface{}{"ok": false, "error": "n must be an integer string"}, false
		}
		maxIter := 20000
		if v, exists := args["max_iterations"]; exists {
			if i, ok := asInt(v); ok {
				maxIter = i
			}
		}
		factors, fully, residual := factorModulus(n, maxIter)
		if !fully {
			return map[string]interface{}{"ok": true, "n": n.String(), "factors": []*big.Int{}, "fully_factored": false, "residual": residual.String()}, true
		}
		vals := make([]string, len(factors))
		for i, f := range factors {
			vals[i] = f.String()
		}
		return map[string]interface{}{"ok": true, "n": n.String(), "factors": vals, "fully_factored": true}, true
	case "wiener_attack":
		n, ok1 := bigFrom(args["n"])
		e, ok2 := bigFrom(args["e"])
		if !ok1 || !ok2 {
			return map[string]interface{}{"ok": false, "error": "n and e must be integer strings"}, false
		}
		ok, d, p, q := wienerAttack(n, e)
		if !ok {
			return map[string]interface{}{"ok": true, "ok_attack": false, "reason": "private exponent not small enough"}, true
		}
		return map[string]interface{}{"ok": true, "ok_attack": true, "d": d.String(), "p": p.String(), "q": q.String()}, true
	case "inventory_crypto_algorithms":
		path, ok := asString(args["path"])
		if !ok {
			return map[string]interface{}{"ok": false, "error": "path is required"}, false
		}
		result, err := inventoryCryptoAlgorithms(path)
		if err != nil {
			return map[string]interface{}{"ok": false, "error": err.Error()}, false
		}
		return result, true
	}
	return map[string]interface{}{"ok": false, "error": fmt.Sprintf("unknown tool: %s", name)}, false
}

func handleJSONRPC(payload map[string]interface{}) map[string]interface{} {
	method, _ := payload["method"].(string)
	id := payload["id"]
	if method == "initialize" {
		return map[string]interface{}{"jsonrpc": "2.0", "id": id, "result": map[string]interface{}{
			"protocolVersion": "2024-11-05", "capabilities": map[string]interface{}{"tools": map[string]interface{}{}},
			"serverInfo": map[string]interface{}{"name": "caw-mcp", "version": "0.1.0"},
		}}
	}
	if method == "tools/list" {
		tools := make([]interface{}, len(toolSchemas))
		for i, tool := range toolSchemas {
			tools[i] = tool
		}
		return map[string]interface{}{"jsonrpc": "2.0", "id": id, "result": map[string]interface{}{"tools": tools}}
	}
	if method == "tools/call" {
		paramsVal, _ := payload["params"].(map[string]interface{})
		name, _ := paramsVal["name"].(string)
		args, _ := paramsVal["arguments"].(map[string]interface{})
		result, ok := runTool(name, args)
		if !ok {
			return map[string]interface{}{"jsonrpc": "2.0", "id": id, "error": map[string]interface{}{"code": -32602, "message": fmt.Sprintf("%v", result)}}
		}
		content, _ := json.Marshal(result)
		return map[string]interface{}{"jsonrpc": "2.0", "id": id, "result": map[string]interface{}{
			"content": []interface{}{map[string]interface{}{"type": "text", "text": string(content)}},
			"isError": false,
		}}
	}
	if method == "notifications/initialized" {
		return map[string]interface{}{}
	}
	return map[string]interface{}{"jsonrpc": "2.0", "id": id, "error": map[string]interface{}{"code": -32601, "message": "method not found"}}
}

func mcpStdio() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024), 1024*1024)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		var payload map[string]interface{}
		if err := json.Unmarshal([]byte(line), &payload); err != nil {
			continue
		}
		response := handleJSONRPC(payload)
		if response == nil {
			continue
		}
		data, _ := json.Marshal(response)
		fmt.Fprintln(out, string(data))
	}
}

func runCLI(args []string) {
	if len(args) == 0 {
		fmt.Fprintln(os.Stderr, "usage: caw cli <analyze-cipher|audit-rsa|pqc-probe> [flags]")
		os.Exit(2)
	}
	switch args[0] {
	case "analyze-cipher":
		text := ""
		for i := 1; i < len(args); i++ {
			if args[i] == "--text" && i+1 < len(args) {
				text = args[i+1]
				i++
			}
		}
		value, length := indexOfCoincidence(text, "upper")
		out := map[string]interface{}{"ok": true, "index_of_coincidence": value, "length": length}
		data, _ := json.Marshal(out)
		fmt.Println(string(data))
	case "audit-rsa":
		nStr, eStr, cStr := "", "", ""
		for i := 1; i < len(args); i++ {
			switch args[i] {
			case "--n":
				if i+1 < len(args) {
					nStr = args[i+1]
					i++
				}
			case "--e":
				if i+1 < len(args) {
					eStr = args[i+1]
					i++
				}
			case "--c":
				if i+1 < len(args) {
					cStr = args[i+1]
					i++
				}
			}
		}
		n, ok1 := new(big.Int).SetString(nStr, 10)
		e, ok2 := new(big.Int).SetString(eStr, 10)
		if !ok1 || !ok2 {
			fmt.Println(`{"ok":false,"error":"n and e must be integers"}`)
			return
		}
		factors, fully, residual := factorModulus(n, 20000)
		ok, d, p, q := wienerAttack(n, e)
		out := map[string]interface{}{"ok": true, "n": n.String(), "e": e.String()}
		if fully {
			vals := make([]string, len(factors))
			for i, f := range factors {
				vals[i] = f.String()
			}
			out["factors"] = vals
		} else {
			out["factors"] = []string{}
			out["residual"] = residual.String()
		}
		if !ok && fully && len(factors) == 2 {
			p, q = factors[0], factors[1]
			phi := new(big.Int).Mul(p, q)
			phi.Sub(phi, p)
			phi.Sub(phi, q)
			phi.Add(phi, big.NewInt(1))
			d = new(big.Int).ModInverse(e, phi)
			ok = d != nil
		}
		if d != nil {
			out["private_exponent"] = d.String()
		}
		if ok {
			out["wiener"] = map[string]interface{}{"d": d.String(), "p": p.String(), "q": q.String()}
		}
		if cStr != "" {
			c, okc := new(big.Int).SetString(cStr, 10)
			if okc && d != nil && p != nil && q != nil {
				phi := new(big.Int).Mul(p, q)
				phi.Sub(phi, p)
				phi.Sub(phi, q)
				phi.Add(phi, big.NewInt(1))
				rel := new(big.Int).Mul(e, d)
				rel.Mod(rel, phi)
				if rel.Cmp(big.NewInt(1)) == 0 {
					dec := new(big.Int).Exp(c, d, n)
					out["decrypted"] = dec.String()
				}
			}
		}
		data, _ := json.Marshal(out)
		fmt.Println(string(data))
	case "pqc-probe":
		path := ""
		for i := 1; i < len(args); i++ {
			if args[i] == "--path" && i+1 < len(args) {
				path = args[i+1]
				i++
			}
		}
		result, err := inventoryCryptoAlgorithms(path)
		if err != nil {
			fmt.Printf(`{"ok":false,"error":%q}`+"\n", err.Error())
			return
		}
		postQuantum := 0
		for _, entry := range result["entries"].([]interface{}) {
			m := entry.(map[string]interface{})
			algo := strings.ToUpper(m["algorithm"].(string))
			if strings.HasPrefix(algo, "ML-KEM") || strings.HasPrefix(algo, "ML-DSA") || strings.HasPrefix(algo, "SLH-DSA") {
				postQuantum++
			}
		}
		result["readiness_score"] = float64(postQuantum) / float64(maxInt(1, result["count"].(int))) * 100
		data, _ := json.Marshal(result)
		fmt.Println(string(data))
	default:
		fmt.Fprintf(os.Stderr, "unknown cli command: %s\n", args[0])
		os.Exit(2)
	}
}

func maxInt(a, b int) int {
	if a > b {
		return a
	}
	return b
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: caw mcp | caw cli <command> [flags] | caw version")
		os.Exit(2)
	}
	switch os.Args[1] {
	case "mcp":
		mcpStdio()
	case "cli":
		runCLI(os.Args[2:])
	case "version":
		fmt.Println("caw-mcp 0.1.0")
	default:
		fmt.Fprintf(os.Stderr, "unknown command: %s\n", os.Args[1])
		os.Exit(2)
	}
}
