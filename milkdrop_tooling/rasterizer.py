import ctypes
import os
import sys
import numpy as np
from PIL import Image
from OpenGL.GL import *
from OpenGL.EGL import *

class MilkdropRasterizer:
    def __init__(self, lib_path, width=800, height=600):
        self.width = width
        self.height = height

        # Load libprojectM
        if not os.path.exists(lib_path):
            raise FileNotFoundError(f"Could not find {lib_path}")
        self.lib = ctypes.CDLL(lib_path)

        # Define C functions
        self.lib.projectm_create.restype = ctypes.c_void_p
        self.lib.projectm_destroy.argtypes = [ctypes.c_void_p]
        self.lib.projectm_set_window_size.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t]
        self.lib.projectm_load_preset_file.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]
        self.lib.projectm_pcm_add_int16.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int16), ctypes.c_uint, ctypes.c_int]
        self.lib.projectm_opengl_render_frame.argtypes = [ctypes.c_void_p]

        # Setup EGL
        self.display = eglGetDisplay(EGL_DEFAULT_DISPLAY)
        major, minor = EGLint(), EGLint()
        eglInitialize(self.display, major, minor)

        config_attribs = [
            EGL_SURFACE_TYPE, EGL_PBUFFER_BIT,
            EGL_BLUE_SIZE, 8,
            EGL_GREEN_SIZE, 8,
            EGL_RED_SIZE, 8,
            EGL_DEPTH_SIZE, 24,
            EGL_RENDERABLE_TYPE, EGL_OPENGL_BIT,
            EGL_NONE
        ]
        config_attribs = (EGLint * len(config_attribs))(*config_attribs)
        configs = (EGLConfig * 1)()
        num_configs = EGLint()
        eglChooseConfig(self.display, config_attribs, configs, 1, num_configs)
        self.config = configs[0]

        eglBindAPI(EGL_OPENGL_API)
        self.context = eglCreateContext(self.display, self.config, EGL_NO_CONTEXT, None)

        pbuffer_attribs = [
            EGL_WIDTH, self.width,
            EGL_HEIGHT, self.height,
            EGL_NONE
        ]
        pbuffer_attribs = (EGLint * len(pbuffer_attribs))(*pbuffer_attribs)
        self.surface = eglCreatePbufferSurface(self.display, self.config, pbuffer_attribs)

        eglMakeCurrent(self.display, self.surface, self.surface, self.context)

        # Initialize projectM
        self.instance = self.lib.projectm_create()
        self.lib.projectm_set_window_size(self.instance, self.width, self.height)

    def rasterize(self, preset_path, audio_path, output_image="output.png", frames=10):
        # Load preset
        self.lib.projectm_load_preset_file(self.instance, preset_path.encode('utf-8'), False)

        # Load audio data
        if os.path.exists(audio_path):
            with open(audio_path, 'rb') as f:
                pcm_data = f.read()
            samples = np.frombuffer(pcm_data, dtype=np.int16)
            # Add audio in chunks to simulate time passing if needed
            # For now just add a chunk
            chunk_size = 512
            samples_ptr = samples.ctypes.data_as(ctypes.POINTER(ctypes.c_int16))
            # projectm_channels: 0=MONO, 1=STEREO
            self.lib.projectm_pcm_add_int16(self.instance, samples_ptr, min(len(samples), 2048), 1)

        # Render frames
        for i in range(frames):
            self.lib.projectm_opengl_render_frame(self.instance)

        # Read pixels
        glPixelStorei(GL_PACK_ALIGNMENT, 1)
        data = glReadPixels(0, 0, self.width, self.height, GL_RGB, GL_UNSIGNED_BYTE)

        # Convert to image
        image = Image.frombytes("RGB", (self.width, self.height), data)
        image = image.transpose(Image.FLIP_TOP_BOTTOM)
        image.save(output_image)
        print(f"Saved rasterized preset to {output_image}")

    def __del__(self):
        if hasattr(self, 'instance'):
            self.lib.projectm_destroy(self.instance)
        if hasattr(self, 'display'):
            eglMakeCurrent(self.display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT)
            eglDestroySurface(self.display, self.surface)
            eglDestroyContext(self.display, self.context)
            eglTerminate(self.display)

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python3 rasterizer.py <libprojectM.so> <preset.milk> <audio.raw> [output.png]")
        sys.exit(1)

    lib_path = sys.argv[1]
    preset_path = sys.argv[2]
    audio_path = sys.argv[3]
    output_image = sys.argv[4] if len(sys.argv) > 4 else "output.png"

    rasterizer = MilkdropRasterizer(lib_path)
    rasterizer.rasterize(preset_path, audio_path, output_image)
