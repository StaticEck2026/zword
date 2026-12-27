//! The OpenGL ES 3 functions used, looked up when the game starts.
#![allow(non_snake_case, clippy::missing_transmute_annotations)]
use std::ffi::{c_char, c_void};
macro_rules! gl { ($($n:ident($($a:ty),*) $(-> $r:ty)?;)*) => {
    #[derive(Clone, Copy)] pub struct Gl { $(pub $n: unsafe extern "system" fn($($a),*) $(-> $r)?),* }
    impl Gl { pub unsafe fn load(f: &dyn Fn(&str) -> *const c_void) -> Gl { Gl { $($n: { let p = f(concat!("gl", stringify!($n))); assert!(!p.is_null(), "no gl{}", stringify!($n)); std::mem::transmute(p) }),* } } }
} }
type U = u32; type I = i32; type F = f32; type P = *const c_void;
gl! {
ActiveTexture(U); AttachShader(U, U); BindAttribLocation(U, U, *const c_char); BindBuffer(U, U); BindFramebuffer(U, U); BindRenderbuffer(U, U); BindSampler(U, U); BindTexture(U, U); BindVertexArray(U); BlendColor(F, F, F, F); BlendEquation(U); BlendFunc(U, U);
BlitFramebuffer(I, I, I, I, I, I, I, I, U, U); BufferData(U, isize, P, U); BufferSubData(U, isize, isize, P); CheckFramebufferStatus(U) -> U; Clear(U); ClearColor(F, F, F, F); ClearDepthf(F); ClearStencil(I); ColorMask(u8, u8, u8, u8); CompileShader(U); CompressedTexImage2D(U, I, U, I, I, I, I, P); CompressedTexSubImage2D(U, I, I, I, I, I, U, I, P);
CreateProgram() -> U; CreateShader(U) -> U; CullFace(U); DeleteBuffers(I, *const U); DeleteFramebuffers(I, *const U); DeleteRenderbuffers(I, *const U); DeleteProgram(U); DeleteShader(U); DeleteTextures(I, *const U); DepthFunc(U); DepthMask(u8); DepthRangef(F, F); Disable(U); DisableVertexAttribArray(U); DrawArrays(U, I, I); DrawElements(U, I, U, P); DrawRangeElements(U, U, U, I, U, P);
Enable(U); EnableVertexAttribArray(U); Finish(); Flush(); FramebufferRenderbuffer(U, U, U, U); FramebufferTexture2D(U, U, U, U, I); GenBuffers(I, *mut U); GenFramebuffers(I, *mut U); GenRenderbuffers(I, *mut U); GenSamplers(I, *mut U); GenTextures(I, *mut U); GenVertexArrays(I, *mut U); GenerateMipmap(U); GetError() -> U; GetIntegerv(U, *mut I); GetVertexAttribiv(U, U, *mut I); GetVertexAttribfv(U, U, *mut f32);
GetProgramInfoLog(U, I, *mut I, *mut c_char); GetProgramiv(U, U, *mut I); GetShaderInfoLog(U, I, *mut I, *mut c_char); GetShaderiv(U, U, *mut I); GetString(U) -> *const c_char; GetUniformLocation(U, *const c_char) -> I; InvalidateFramebuffer(U, I, *const U); LinkProgram(U); MapBufferRange(U, isize, isize, U) -> *mut c_void; PixelStorei(U, I); PolygonOffset(F, F); ReadPixels(I, I, I, I, U, U, *mut c_void); RenderbufferStorage(U, U, I, I); RenderbufferStorageMultisample(U, I, U, I, I);
SamplerParameterf(U, U, F); SamplerParameteri(U, U, I); Scissor(I, I, I, I); ShaderSource(U, I, *const *const c_char, *const I); StencilFunc(U, I, U); StencilMask(U); StencilOp(U, U, U); TexImage2D(U, I, I, I, I, I, U, U, P); TexParameteri(U, U, I); TexStorage2D(U, I, U, I, I); TexSubImage2D(U, I, I, I, I, I, U, U, P); Uniform1i(I, I); Uniform4fv(I, I, *const F); UnmapBuffer(U) -> u8; UseProgram(U); VertexAttrib4f(U, F, F, F, F); VertexAttribPointer(U, I, U, u8, I, P); Viewport(I, I, I, I);
}
