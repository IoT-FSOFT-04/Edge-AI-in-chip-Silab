"""Re-link the team's existing BRD2608A base objects with CPU-only KWS."""
from pathlib import Path
import re, subprocess, hashlib, argparse, wave, struct
parser = argparse.ArgumentParser()
parser.add_argument('--self-test', action='store_true')
parser.add_argument('--profile', action='store_true')
args = parser.parse_args()
root = Path(__file__).resolve().parent
import os, shutil
build = Path(os.getenv('YESNO_BUILD',root.parent/'firmware/cmake_gcc/build')).resolve()
compiler = os.getenv('YESNO_GCC') or shutil.which('arm-none-eabi-gcc')
if not compiler:
    parser.error('Set YESNO_GCC to the full path of arm-none-eabi-gcc.exe')
tools = Path(compiler).resolve().parent
if 'YESNO_SDK' not in os.environ:
    parser.error('Set YESNO_SDK to the AI/ML package directory containing compiled_model')
sdk = Path(os.environ['YESNO_SDK']).resolve()
out = root/('test_build' if args.self_test else 'profile_build' if args.profile else 'cpu_build')
out.mkdir(exist_ok=True)
model = (root/'micro_speech_quantized.tflite').read_bytes()
if hashlib.sha256(model).hexdigest() != '09e5e2a9dfb2d8ed78802bf18ce297bff54281a66ca18e0c23d69ca14f822a83':
    raise ValueError('Expected the verified Google Micro Speech model')
(out/'model.inc').write_text('\n'.join(','.join(map(str,model[i:i+24]))+',' for i in range(0,len(model),24)))
rules = (build/'CMakeFiles/impl-base.ninja').read_text().splitlines()
def value(name, start=0):
    return next(l.split(' = ',1)[1] for l in rules[start:] if l.startswith('  '+name+' = '))
start = next(i for i,l in enumerate(rules) if '/voice_control_light.cc.obj:' in l)
def run(tool,*args):
    subprocess.run([tools/('arm-none-eabi-'+tool+'.exe'),*args],cwd=out,check=True)
flags = ' '.join(value(key,start) for key in ['DEFINES','INCLUDES','FLAGS'])
if args.profile:
    flags += ' -DYES_NO_PROFILE'
if args.self_test:
    flags += ' -DYES_NO_SELF_TEST'
    for label in ('yes','no'):
        with wave.open(str(root/(label+'_1000ms.wav')),'rb') as f:
            assert (f.getnchannels(),f.getframerate(),f.getsampwidth(),f.getnframes()) == (1,16000,2,16000)
            samples = struct.unpack('<16000h',f.readframes(16000))
        (out/(label+'.inc')).write_text('\n'.join(','.join(map(str,samples[i:i+20]))+',' for i in range(0,len(samples),20)))
(out/'compile.rsp').write_text(flags+' -I. -fstack-usage')
link = next(l for l in rules if l.startswith('build base/') and '.out: C_EXECUTABLE_LINKER' in l)
# The vendor graph requires a Silicon Labs model context after each op.
# Direct MicroInterpreter instances must use the generic TFLM graph.
exclude = ('/voice_control_light.cc.obj', '/compiled_model/kernels/mvpv1/',
           '/recognize_commands.cc.obj', '/voice_control_light_config.cc.obj',
           '/micro_interpreter_graph.cc.obj', '/cmsis_nn/depthwise_conv.cc.obj',
           '/cmsis_nn/fully_connected.cc.obj','/cmsis_nn/softmax.cc.obj')
objects = [(build/x).as_posix() for x in link.split()
           if x.endswith('.obj') and not any(k in x for k in exclude)]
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
sources = [root/'yes_no.cc', local_graph, kernels/'reshape.cc']
sources.extend(cmsis/(k+'.cc') for k in ('depthwise_conv','fully_connected','softmax'))
for source in sources:
    obj = source.stem+'.o'
    options = ['-UTFLITE_MICRO_CMSIS_KERNEL_REGISTRATIONS_DISABLED', '-O3'] if source.parent==cmsis else []
    run('g++','@compile.rsp',*options,'-c',source,'-o',obj)
    objects.insert(0,obj)
flags = re.sub(r'-Wl,-Map=\S+', '-Wl,-Map=yes_no.map',value('LINK_FLAGS'))
(out/'link.rsp').write_text('\n'.join([flags,*objects,value('LINK_LIBRARIES')]))
run('gcc','@link.rsp','-o','yes_no.out')
run('size','yes_no.out')
run('objcopy','-O','srec','yes_no.out','yes_no.s37')
