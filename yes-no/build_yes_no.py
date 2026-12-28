"""Build the current VoiceLED BLE sources with Google Micro Speech on CPU."""
import os
import re
import shutil
import subprocess
import argparse
import hashlib
import struct
import wave
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--self-test', action='store_true')
parser.add_argument('--profile', action='store_true')
args = parser.parse_args()
root = Path(__file__).resolve().parent
fw = root.parent / 'firmware'
cmake = fw / 'cmake_gcc'
installs = Path(os.getenv('SLT_INSTALLS', Path.home()/'.silabs/slt/installs')).resolve()
sdk = Path(os.getenv('YESNO_SDK', installs/'conan/p/aiml41a3bfdb2d14e/p')).resolve()
if 'YESNO_GCC' in os.environ:
    os.environ['ARM_GCC_DIR'] = Path(os.environ['YESNO_GCC']).resolve().parents[1].as_posix()
out = root/('test_build' if args.self_test else 'profile_build' if args.profile else 'cpu_build')
out.mkdir(exist_ok=True)
model = (root/'micro_speech_quantized.tflite').read_bytes()
if hashlib.sha256(model).hexdigest() != '09e5e2a9dfb2d8ed78802bf18ce297bff54281a66ca18e0c23d69ca14f822a83':
    raise ValueError('Expected the verified Google Micro Speech model')
(out/'model.inc').write_text('\n'.join(','.join(map(str,model[i:i+24]))+',' for i in range(0,len(model),24)))
if args.self_test:
    for label in ('yes','no'):
        with wave.open(str(root/(label+'_1000ms.wav')),'rb') as f:
            assert (f.getnchannels(),f.getframerate(),f.getsampwidth(),f.getnframes()) == (1,16000,2,16000)
            samples = struct.unpack('<16000h',f.readframes(16000))
        (out/(label+'.inc')).write_text('\n'.join(','.join(map(str,samples[i:i+20]))+',' for i in range(0,len(samples),20)))
kernels = sdk/'third_party/tflite-micro/tensorflow/lite/micro/kernels'
# Keep the graph ABI of libtflm.a. Omit only the model wrapper's optional
# callback in a local build copy, as the direct interpreter has no wrapper.
graph = sdk/'compiled_model/third_party/tflite_micro/tensorflow/lite/micro/micro_interpreter_graph.cc'
callback = """    TFLITE_MICRO_MODEL_INVOKE_LAYER_CALLBACK(
      subgraph_idx,
      current_operator_index_,
      invoke_status
    );"""
source_text = graph.read_text()
if source_text.count(callback) != 1:
    raise RuntimeError("Check the SDK graph callback before building this version")
local_graph = out/graph.name
local_graph.write_text(source_text.replace(callback, '    // Direct TFLM: no Silabs model callback.'))
cmsis = graph.parent/'kernels/cmsis_nn'

# Use the SLC target list from this checkout. Localize the generated paths
# in the build directory only, leaving Studio's project files untouched.
project = next(cmake.glob('*micriumos.cmake'))
content = project.read_text().split('# BEGIN_SIMPLICITY_STUDIO_METADATA')[0]
content = re.sub(r'(?i)[A-Z]:/Users/[^/]+/\.silabs/slt/installs', installs.as_posix(), content)
content = re.sub(r'\$\{SDK_PATH\}/\.\./\.\./aiml[\w-]+/p/', sdk.as_posix()+'/', content)
content = content.replace('${CMAKE_CURRENT_LIST_DIR}/../autogen/', fw.as_posix()+'/autogen/')
content = content.replace('"../', '"'+fw.as_posix()+'/')
for name in ('app.c', 'led_control.c', 'ble_led_service.c', 'autogen/gatt_db.c'):
    if f'/{name}"' not in content:
        raise RuntimeError(f'Missing VoiceLED source: {name}')
exclude = ('/voice_control_light.cc"', '/compiled_model/kernels/mvpv1/',
           '/recognize_commands.cc"', '/voice_control_light_config.cc"',
           '/micro_interpreter_graph.cc"')
content = '\n'.join(line for line in content.splitlines()
                    if not any(k in line for k in exclude))
(out/project.name).write_text(content)
options = ['YES_NO_PROFILE'] if args.profile else []
if args.self_test:
    options.append('YES_NO_SELF_TEST')
optimized = ' '.join(f'"{cmsis.as_posix()}/{k}.cc"' for k in
                     ('depthwise_conv', 'fully_connected', 'softmax'))
settings = f"""
target_sources(slc PRIVATE "{root.as_posix()}/yes_no.cc"
    "{local_graph.as_posix()}" "{kernels.as_posix()}/reshape.cc")
target_include_directories(slc PRIVATE "{out.as_posix()}")
set_source_files_properties("{root.as_posix()}/yes_no.cc" PROPERTIES
    COMPILE_DEFINITIONS "{';'.join(options)}")
set_source_files_properties({optimized} PROPERTIES
    COMPILE_OPTIONS "-UTFLITE_MICRO_CMSIS_KERNEL_REGISTRATIONS_DISABLED;-O3")
set_target_properties({project.stem} PROPERTIES OUTPUT_NAME yes_no)
"""
(out/'CMakeLists.txt').write_text((cmake/'CMakeLists.txt').read_text()+settings)
build = out/'build'
subprocess.run(['cmake', '-S', out, '-B', build, '-G', 'Ninja Multi-Config',
                '-DCMAKE_CONFIGURATION_TYPES=base', f'-DCMAKE_TOOLCHAIN_FILE={cmake.as_posix()}/toolchain.cmake'], check=True)
subprocess.run(['cmake', '--build', build, '--config', 'base', '--parallel', '6'], check=True)
artifacts = build/'base'
binary = (artifacts/'yes_no.bin').read_bytes()
if (binary.count(model) != 1 or b'EFR32 VoiceLED' not in binary
        or b'BLE: Advertising started' not in binary or b'YES/NO BLE CPU' not in binary):
    raise RuntimeError('Expected one Google Micro Speech model and VoiceLED GATT name')
shutil.copyfile(artifacts/'yes_no.s37', out/'yes_no.s37')
print('Verified YES/NO + BLE:', out/'yes_no.s37')
