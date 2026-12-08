//! mvcore -- the multiverse game's hot numeric cores, compiled to WebAssembly (../mvcore.wasm, loaded by
//! ../wasmcore.js). No bindings generator: memory is handed over by alloc/dealloc and read as typed arrays.
//!   sdf  the sculpted bodies' signed-distance field (sculpt.js field): the workers' dress and shape builds
//!   png  the pregen tiles' PNG decoder (pregen_tiles.js pngRGBA): inflate and unfilter
//!   cavity  a face's smoothed normals and hollows (facecavity.js)
//! Both give the very bits the JS gives (build/wasmcheck.html compares them).
use std::alloc::{alloc as sys_alloc, dealloc as sys_dealloc, Layout};

pub mod sdf;
pub mod png;
pub mod cavity;

#[no_mangle]
pub extern "C" fn alloc(bytes: usize) -> *mut u8 { if bytes == 0 { return 8 as *mut u8; } unsafe { sys_alloc(Layout::from_size_align_unchecked(bytes, 8)) } }
#[no_mangle]
pub extern "C" fn dealloc(ptr: *mut u8, bytes: usize) { if bytes > 0 { unsafe { sys_dealloc(ptr, Layout::from_size_align_unchecked(bytes, 8)) } } }
