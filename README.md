# Cryptographic Agent Workbench (CAW)

CAW adalah workbench analisis kriptografi multi-agen dan multi-bahasa yang
menggabungkan penalaran agen dengan perhitungan serta verifikasi oleh code
deterministik. Tujuannya bukan membuat model menulis kesimpulan yang meyakinkan,
melainkan memastikan setiap klaim yang keluar punya bukti dan lolos gerbang
verifikasi sebelum dilaporkan sebagai hasil.

Proyek ini dibuat untuk data sintetis, CTF, test vector, dan sistem yang kamu
miliki atau punya izin eksplisit untuk diuji. CAW bukan alat serang untuk
sistem produksi atau pihak lain.

## Ide inti

- **Agen memutuskan dan menjelaskan; code menghitung.** Output LLM/planner tidak
  dipercaya untuk aritmetika, faktor, kunci, keputusan validitas, atau skor.
- **Kontrak task didefinisikan lebih dulu.** Setiap run punya input, output,
  kriteria berhasil, batas lingkup, dan tool yang diizinkan.
- **Verifikasi independen dari prose agen.** Gate memeriksa cakupan kontrak,
  provenance bukti, recomputation, dan guard lingkup. Kalau gagal, run tidak
  release dan agen bisa direvisi sampai dua kali.
- **Multi-bahasa, tapi fokus ke Python.** Python untuk orchestrasi/agen/harness;
  Go untuk MCP server/CLI; Rust dan C sebagai komponen referensi; TypeScript
  untuk dashboard evaluasi.

## Cakupan

CAW memiliki:

- 18 tool deterministik untuk cipher klasik, RSA (factoring, Wiener, common
  modulus), sirkuit ZK toy, side-channel/padding-oracle simulasi, dan inventaris/rencana PQC.
- 5 knowledge pack per subbidang: klasik, public-key, ZK, side-channel, PQC.
- Agen spesialis dan evaluator:
  `CipherAnalyst`, `PublicKeyAuditor`, `ImplementationAuditor`,
  `ZKCircuitAuditor`, `PQCMigrator`, dan `Evaluator`; `Verifier` berperan
  sebagai tool/langkah verifikasi.
- Mekanisme report yang menghasilkan `artifact.json`, `state.json`, dan
  `verification.md`, serta pemeriksaan ulang untuk artifact tersimpan.
- MCP subset JSON-RPC: `initialize`, `tools/list`, dan `tools/call`.
- Benchmark sintetis dengan kebijakan deterministic dan baseline naif, plus skrip
  reproduksi per kasus.

## Arsitektur

```mermaid
flowchart LR
    CLI[MCP / CLI] --> O[Orchestrator Python]
    O --> S[(State graph)]
    O --> A[Agen spesialis]
    A --> T[Layer tool deterministik]
    T --> K[Knowledge pack]
    T --> V[Gate verifikasi]
    V -->|pass| R[Artifact / report]
    V -->|fail| A
    R --> D[Dashboard TypeScript]
```

Alur singkat: orchestrator memilih kontrak, agen menghasilkan klaim dan bukti
dari tool, gate menilai ulang dengan kode deterministik, lalu artefak hanya
release jika semua pemeriksaan lulus. Kalau gagal, detail kegagalan diberikan
kembali ke agen untuk revisi. Dokumen arsitektur penuh ada di
`docs/architecture.md`.

## Instalasi

Prasyarat inti: Python 3.11 ke atas. Rust, Go, C, dan Node.js hanya diperlukan
jika ingin membangun/menguji komponen tersebut. Core Python memakai standar
library; dependensi tambahan seperti `z3-solver`, `sympy`, `pycryptodome`, dan
`cryptography` bersifat opsional untuk alur lanjutan.

```bash
git clone https://github.com/MaruNeta/Cryptograph-Agentic-Workbench.git
cd Cryptographic-Agentic-Workbench

python3 -m venv .venv
source .venv/bin/activate
# Windows: .venv\Scripts\activate

python -m pip install --upgrade pip
pip install -e ".[dev]"

python -m caw --version
python -m caw verify --all
```

Jika `caw` belum ada di `PATH`, gunakan `python -m caw` di seluruh dokumentasi.

Lalu, komponen opsional:

```bash
# Rust
cd crates/crypto-core
cargo test --release
cargo build --release
cd ../..

# Go
cd go/caw-mcp
go test ./...
go build ./...
cd ../..

# Dashboard TypeScript
cd web/dashboard
npm install
npm run build
cd ../..
```

Primitif C ada di `c/primitive-reference/` dan butuh compiler C serta `make`.
Di environment ini komponen C belum dibangun/terverifikasi; lihat
`docs/known-gaps.md`.

### Konfigurasi LLM (opsional)

Default CAW deterministik. Planner LLM opsional dan hanya dipakai bila
dikonfigurasi:

```bash
export CAW_LLM_BASE_URL=http://localhost:11434/v1
export CAW_LLM_API_KEY=ollama
export CAW_LLM_MODEL=deepseek-r1:32b
```

Untuk memaksa jalur deterministik ketika base URL tersedia:

```bash
export CAW_USE_LLM_PLAN=0
```

Jangan simpan API key di README; gunakan environment variable atau secret manager.

## Contoh pemakaian

```bash
# Analisis cipher klasik
python -m caw analyze-cipher --text "LXFOPVEFRNHR" --alphabet upper

# Audit RSA test vector
python -m caw audit-rsa --n 3233 --e 17 --c 2790

# Demo sirkuit ZK under-constrained
python -m caw audit-zk --demo under-constrained

# Simulasi padding-oracle/leakage
python -m caw assess-sidechannel --mode padding --oracle-mode error_detail

# Inventaris dan rencana migrasi PQC
python -m caw plan-pqc-migration --path ./examples/sample-service

# Jalankan benchmark sintetis
python -m caw run-benchmark --suite synthetic --json

# Verifikasi artifact dari run
python -m caw verify-artifact reports/<run-id>/artifact.json
```

String cipher singkat seperti contoh pertama mungkin terlalu pendek untuk
recovery key yang andal. Untuk kasus nyata, gunakan teks lebih panjang atau
kasus benchmark. Perintah lain: `python -m caw tools`, `python -m caw verify --all`,
dan `python -m caw <command> --help`.

## Hasil benchmark

Suite sintetis saat ini memakai 7 task: 3 task tier 1 dan 4 task tier 2.

```text
deterministic: 7/7 benar, skor 100.0
baseline:      0/7 benar
tier 1:        3/3
tier 2:        4/4
waktu:         sekitar 1.4 detik per run pada mesin ini
self-test:     9/9 lewat `python -m caw verify --all`
```

Ini ukuran plumbing/smoke test untuk suite sintetis, bukan replikasi benchmark
publik. `--suite cryptanalysisbench` dan `--suite ctftiny` saat ini merupakan
alias ke suite sintetis yang terbundled; data publiknya tidak ikut dikemas.

## Struktur repository

```text
Cryptographic-Agentic-Workbench/
├── caw/                    # Python: orchestrator, agen, knowledge pack, tools
├── crates/crypto-core/     # Rust: komponen referensi/performance
├── go/caw-mcp/             # Go: MCP server/CLI
├── c/primitive-reference/  # C: primitif referensi + KAT FIPS-197
├── web/dashboard/          # TypeScript: dashboard evaluasi
├── benchmarks/             # Task sintetis + hasil run
├── reproduce/              # Skrip reproduksi per kasus
├── docs/                   # Arsitektur, verifikasi, metodologi, known gaps
├── examples/sample-service # Contoh inventaris PQC statis
├── tests/                  # pytest
├── reports/                # Artefak/state/verification dari run
├── legal.md                # Batas hukum dan etika
├── pyproject.toml
└── README.md
```

`benchmarks/results/` dan `reports/` berisi hasil run; isinya bisa tumbuh saat
CAW dijalankan.

## Status verifikasi

Di environment pengembangan ini:

| Komponen | Status |
|---|---|
| Python core | 18 tool, 5 knowledge pack, benchmark 7/7 100%, self-test 9/9, pytest 14/14 |
| Go | `go test ./...` dan `go build ./...` lulus; smoke test MCP lulus |
| TypeScript | `npm run build` (strict `tsc`) lulus |
| Rust | `cargo test --release` 3/3 dan `cargo build --release` lulus |
| C | Sumber, Makefile, dan KAT FIPS-197 ada, tetapi belum dibangun/terverifikasi di environment ini. Tanpa klaim verifikasi C; jalankan `make test` pada host bercompiler C. |

Perilaku browser dashboard dan report loading tidak diuji secara ekstensif di
environment ini. Jalankan `python -m caw verify --all` setelah instalasi untuk
memeriksa kondisi terkini.

## Keterbatasan

- Cipher klasik menjangkau teks alfabet Latin Vigenère/Caesar-style; cipher modern
  dan bahasa non-Latin di luar lingkup.
- Factoring RSA dan Wiener dibatasi; hasil negatif bukan bukti sistem aman.
- ZK hanya sirkuit toy R1CS/transcript, bukan audit SNARK/STARK atau trusted setup.
- Side-channel bersifat simulasi sintetis; tidak ada pengukuran hardware, oracle
  remote, atau serangan timing nyata.
- Inventaris PQC berupa pencocokan identifier statis dan skor policy-defined;
  bukan bukti penggunaan algoritma, ukuran kunci, atau kepatuhan.
- Gate verifikasi bukan sistem bukti formal. Jika agen dan verifier memakai code
  yang sama dan buggy, kegagalan implikasi tool bisa tidak terdeteksi; review
  dan tes independen tetap dibutuhkan.
- Public benchmark tidak didownload/direproduksi; nama suite publik hanya alias
  suite sintetis.
- Integrasi LLM opsional; perilaku model, pinning versi, dan provider tidak
  diuji secara live di environment ini.
- CAW bukan pengganti review ahli, formal verification, atau pengujian sertifikasi.

Lihat `docs/known-gaps.md` untuk rincian status lingkungan dan celah yang
terdokumentasi.

## Keamanan dan legal

Gunakan hanya pada data sintetis, CTF, test vector, atau sistem yang kamu miliki/
punya izin eksplisit. Jangan menggunakan CAW untuk menguji sistem pihak lain
tanpa izin. Lihat `legal.md`.

## Lisensi

MIT. Lihat `LICENSE`.