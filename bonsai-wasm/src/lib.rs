//! Browser transport for the upstream Bonsai reference key generator.
//! This does not construct a Bitcoin address, script or transaction.
use std::cell::RefCell;
use zeroize::Zeroize;
use zpq_blake2_160::{KeyMode, SigningKey, PUBLIC_KEY_BYTES};

struct Buffers { input: Box<[u8; 60]>, output: Box<[u8; PUBLIC_KEY_BYTES]> }
thread_local! {
    static IO: RefCell<Buffers> = RefCell::new(Buffers { input: Box::new([0; 60]), output: Box::new([0; PUBLIC_KEY_BYTES]) });
}

#[no_mangle]
pub extern "C" fn input_ptr() -> *mut u8 { IO.with(|io| io.borrow_mut().input.as_mut_ptr()) }
#[no_mangle]
pub extern "C" fn output_ptr() -> *const u8 { IO.with(|io| io.borrow().output.as_ptr()) }
#[no_mangle]
pub extern "C" fn public_key_len() -> u32 { PUBLIC_KEY_BYTES as u32 }
#[no_mangle]
pub extern "C" fn clear_buffers() { IO.with(|io| { let mut io=io.borrow_mut(); io.input.zeroize(); io.output.zeroize(); }); }

#[no_mangle]
pub extern "C" fn derive_public_key() -> u32 {
    IO.with(|io| {
        let mut io=io.borrow_mut();
        let mut secret=[0u8;40]; secret.copy_from_slice(&io.input[..40]);
        let mut public_seed=[0u8;20]; public_seed.copy_from_slice(&io.input[40..]);
        io.input.zeroize();
        let key=SigningKey::from_seed(KeyMode::Regular, &mut secret, public_seed);
        io.output.copy_from_slice(&key.public_key());
        secret.zeroize();
        1
    })
}

/// Verifies an upstream public known-answer vector and rejects a damaged copy.
/// No private key is used by this interoperability check.
#[no_mangle]
pub extern "C" fn reference_self_test() -> u32 {
    let pk=include_bytes!("../vectors/pk.bin");
    let msg=include_bytes!("../vectors/130.msg");
    let sig=include_bytes!("../vectors/130.sig");
    if !zpq_blake2_160::verify(pk,msg,b"",sig) { return 0; }
    let mut changed=*sig; changed[0]^=1;
    if zpq_blake2_160::verify(pk,msg,b"",&changed) { return 0; }
    1
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn upstream_signature_interoperability() {
        let public_key=include_bytes!("../vectors/pk.bin");
        let message=include_bytes!("../vectors/130.msg");
        let signature=include_bytes!("../vectors/130.sig");
        assert!(zpq_blake2_160::verify(public_key,message,b"",signature));
        let mut bad=signature.to_vec(); bad[0]^=1;
        assert!(!zpq_blake2_160::verify(public_key,message,b"",&bad));
    }
    #[test]
    fn generated_key_signs_and_verifies_with_upstream() {
        let mut secret=[1u8;40]; let seed=[3u8;20];
        let key=SigningKey::from_seed(KeyMode::Regular,&mut secret,seed);
        assert_eq!(secret,[0u8;40]);
        let sig=key.sign(b"public integration test",b"bonsai.browser.test").unwrap();
        assert!(zpq_blake2_160::verify(&key.public_key(),b"public integration test",b"bonsai.browser.test",&sig));
        assert!(!zpq_blake2_160::verify(&key.public_key(),b"changed message",b"bonsai.browser.test",&sig));
    }
}

