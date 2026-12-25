"""Alice and Bob agree on a key with ML-KEM-768 while someone alters what they send."""

from __future__ import annotations

import os
from collections.abc import Callable

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from kyber_py.ml_kem import ML_KEM_768

Channel = Callable[[str, bytes], bytes]  # what the attacker does with each message


def honest(name: str, data: bytes) -> bytes:
    return data


def flip_one_bit(target: str) -> Channel:
    """An attacker who changes the last bit of one kind of message and lets the rest through."""
    return lambda name, data: data[:-1] + bytes([data[-1] ^ 1]) if name == target else data


def aes_key(secret: bytes) -> bytes:
    return HKDF(SHA256(), 32, salt=None, info=b"quantum-algorithms-lab").derive(secret)


def send(message: bytes, channel: Channel) -> tuple[bytes | None, dict[str, int]]:
    """One message from Alice to Bob. Returns what Bob reads, or None if he rejects it, and the sizes sent."""
    public, private = ML_KEM_768.keygen()
    sizes = {"public key": len(public)}
    secret, capsule = ML_KEM_768.encaps(channel("public key", public))
    sizes["capsule"] = len(capsule)
    nonce = os.urandom(12)
    sealed = nonce + AESGCM(aes_key(secret)).encrypt(nonce, message, None)
    sizes["message"] = len(sealed)
    key = aes_key(ML_KEM_768.decaps(private, channel("capsule", capsule)))
    received = channel("message", sealed)
    try:
        return AESGCM(key).decrypt(received[:12], received[12:], None), sizes
    except InvalidTag:
        return None, sizes
