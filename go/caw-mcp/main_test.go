package main

import (
	"encoding/json"
	"math/big"
	"strings"
	"testing"
)

func TestIndexOfCoincidenceEnglishVsRandom(t *testing.T) {
	english := strings.Repeat("THE HISTORY OF THE MOTIVATION FOR CRYPTOGRAPHY IS LONG AND INTERESTING. ", 20)
	randomChars := make([]byte, 0, len(english))
	for i := 0; i < len(english); i++ {
		randomChars = append(randomChars, byte('A'+((i*7+3)%26)))
	}
	englishIC, _ := indexOfCoincidence(english, "upper")
	randomIC, _ := indexOfCoincidence(string(randomChars), "upper")
	if englishIC <= randomIC+0.01 {
		t.Fatalf("expected English IC (%v) to exceed random IC (%v)", englishIC, randomIC)
	}
}

func TestFactorModulusSmallAndMedium(t *testing.T) {
	tests := []struct {
		n    string
		want []string
	}{
		{"3233", []string{"53", "61"}},
		{"1000036000099", []string{"1000003", "1000033"}},
	}
	for _, tt := range tests {
		n, _ := new(big.Int).SetString(tt.n, 10)
		factors, fully, _ := factorModulus(n, 200000)
		if !fully {
			t.Fatalf("expected full factorization of %s", tt.n)
		}
		got := make([]string, len(factors))
		for i, f := range factors {
			got[i] = f.String()
		}
		if strings.Join(got, ",") != strings.Join(tt.want, ",") {
			t.Fatalf("factor %s = %v, want %v", tt.n, got, tt.want)
		}
	}
}

func TestWienerAttack(t *testing.T) {
	p := big.NewInt(1000003)
	q := big.NewInt(1000033)
	phi := new(big.Int).Mul(p, q)
	phi.Sub(phi, p)
	phi.Sub(phi, q)
	phi.Add(phi, big.NewInt(1))
	d := big.NewInt(127)
	for new(big.Int).Mod(d, phi).Sign() == 0 {
		d.Add(d, big.NewInt(2))
	}
	e := new(big.Int).ModInverse(d, phi)
	n := new(big.Int).Mul(p, q)
	ok, gotD, _, _ := wienerAttack(n, e)
	if !ok || gotD.Cmp(d) != 0 {
		t.Fatalf("wiener failed: ok=%v d=%v want %v", ok, gotD, d)
	}
}

func TestInventorySampleService(t *testing.T) {
	result, err := inventoryCryptoAlgorithms("../../examples/sample-service")
	if err != nil {
		t.Fatal(err)
	}
	count := result["count"].(int)
	if count < 10 {
		t.Fatalf("expected at least 10 entries, got %d", count)
	}
	entries := result["entries"].([]interface{})
	foundMLKEM := false
	for _, entry := range entries {
		m := entry.(map[string]interface{})
		if m["algorithm"] == "ML-KEM-768" {
			foundMLKEM = true
		}
		if m["algorithm"] == "DSA" {
			// DSA should not be double-reported from inside ML-DSA-65.
			t.Fatalf("standalone DSA unexpectedly reported: %v", m)
		}
	}
	if !foundMLKEM {
		t.Fatalf("ML-KEM-768 not found in inventory")
	}
}

func TestMCPToolsListAndCall(t *testing.T) {
	list := handleJSONRPC(map[string]interface{}{"jsonrpc": "2.0", "id": float64(1), "method": "tools/list"})
	result := list["result"].(map[string]interface{})
	tools := result["tools"].([]interface{})
	if len(tools) < 4 {
		t.Fatalf("expected at least 4 tools, got %d", len(tools))
	}

	call := handleJSONRPC(map[string]interface{}{
		"jsonrpc": "2.0",
		"id":      float64(2),
		"method":  "tools/call",
		"params": map[string]interface{}{
			"name": "factor_modulus",
			"arguments": map[string]interface{}{
				"n": "3233",
			},
		},
	})
	resultJSON := call["result"].(map[string]interface{})
	content := resultJSON["content"].([]interface{})
	text := content[0].(map[string]interface{})["text"].(string)
	var parsed map[string]interface{}
	if err := json.Unmarshal([]byte(text), &parsed); err != nil {
		t.Fatal(err)
	}
	if parsed["ok"] != true {
		t.Fatalf("tool failed: %v", parsed)
	}
	factors := parsed["factors"].([]interface{})
	if len(factors) != 2 || factors[0] != "53" || factors[1] != "61" {
		t.Fatalf("unexpected factors: %v", factors)
	}
}
