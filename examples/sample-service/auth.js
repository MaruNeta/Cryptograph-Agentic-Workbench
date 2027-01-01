// Sample service for PQC inventory exercises. Synthetic, non-production.
const crypto = require("crypto");

// TLS-ish key exchange placeholder (legacy, needs migration).
const rsaKey = crypto.generateKeyPairSync("rsa", { modulusLength: 2048 });

// Signatures currently use ECDSA P-256.
const signer = crypto.generateKeyPairSync("ec", { namedCurve: "P-256" });

// Password hashing uses an obsolete digest in this example.
const legacyDigest = crypto.createHash("md5").update("password").digest("hex");

module.exports = { rsaKey, signer, legacyDigest };