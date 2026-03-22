#!/usr/bin/env python
# coding: utf-8

# In[1]:


import chipwhisperer as cw
import time
from tqdm import tqdm
import numpy as np
import timeit2 as timeit


scope = cw.scope()

# In[37]:
target = cw.target(scope, cw.targets.SimpleSerial) #cw.targets.SimpleSerial can be omitted
scope.default_setup()
PLATFORM = "CWLITEXMEGA"

def reset_target(scope):
    if PLATFORM == "CW303" or PLATFORM == "CWLITEXMEGA":
        scope.io.pdic = 'low'
        time.sleep(0.1)
        scope.io.pdic = 'high_z' #XMEGA doesn't like pdic driven high
        time.sleep(0.1) #xmega needs more startup time
    elif "neorv32" in PLATFORM.lower():
        raise IOError("Default iCE40 neorv32 build does not have external reset - reprogram device to reset")
    elif PLATFORM == "CW308_SAM4S":
        scope.io.nrst = 'low'
        time.sleep(0.25)
        scope.io.nrst = 'high_z'
        time.sleep(0.25)
    else:
        scope.io.nrst = 'low'
        time.sleep(0.05)
        scope.io.nrst = 'high_z'
        time.sleep(0.05)

def capture_traces(subkey, repeats = 10):
    sample_count = 4000
    scope.adc.samples = sample_count
    traces = []

    # Capture traces
    for key in tqdm(range(2)):
        key_traces = []
        fullKey = key<<(subkey*8)
        target.simpleserial_write('k', bytearray(fullKey.to_bytes(16, 'big')))
        for _ in range(repeats):
            target.flush()
            scope.arm()
            target.simpleserial_write('p', bytearray([0]*16))
            ret = scope.capture()
            if ret:
                print("ERROR")
            trace = scope.get_last_trace()
            key_traces.append(trace)
        traces.append(key_traces)
    return traces

def extractMeas(measurements):
    meas = [[[],[]],[[],[]]]
    for sample in range(1000):
        for subkey in range(2):
            for key in range(2):
                traces = measurements[sample][subkey][key]
                meas[subkey][key].extend(traces)

    return meas

def loadArray(subkey, TEST):
    #  return (np.load(f'3500x100/traces 3500x100/subkey_{subkey}.npy'))
    if TEST == 'SEQUENTIAL':
        meas = (np.load(f'meas.npy'))
    else:
        meas = (np.load(f'meas.npy'))
    return meas[subkey]

# Von Neumann Extractor
def von_neumann_extractor(bit_string):
    extracted_bits = []

    # Process the bit string in pairs
    for i in range(0, len(bit_string) - 1, 2):
        bit1 = bit_string[i]
        bit2 = bit_string[i + 1]

        # Only keep the pairs that are different
        if bit1 == '0' and bit2 == '1':
            extracted_bits.append('0')
        elif bit1 == '1' and bit2 == '0':
            extracted_bits.append('1')

    return ''.join(extracted_bits)

def aggressive_xor_folding(bit_string, num_passes=3):
    folded_bits = bit_string

    for pass_num in range(num_passes):
        new_folded_bits = []

        # Vary the offset for each pass to change the mixing pattern
        offset = (pass_num + 1) % len(folded_bits)

        for i in range(0, len(folded_bits) - offset, 2):
            # XOR pairs of bits with a certain offset
            bit1 = folded_bits[i]
            bit2 = folded_bits[i + offset]  # Use varying offset for each pass
            xor_result = str(int(bit1) ^ int(bit2))
            new_folded_bits.append(xor_result)

        folded_bits = ''.join(new_folded_bits)  # Update folded bits for next pass

    return folded_bits


def TRNG(meas, TEST, REPEATS):
    bit_string = ''
    bigArray = []
    bigMeans = []
    for i in tqdm(range(2)):
        Array = meas[i]
        for j in range(2):
            array = Array[j]
            means = np.mean(array, axis=0)
            bigArray.append(array)
            bigMeans.append(means)

    bit_list = []
    # Using the noise to decide which bit will be next:
    for i in range(4):
        Array = bigArray[i]
        print(f"Array {i} shape: {np.shape(Array)}")
        means = bigMeans[i]
        for time in range(3000, 4000):
            for trace in range(REPEATS):
                bit_list.append('1' if Array[trace][time] > means[time] else '0')

    bit_string = ''.join(bit_list)

    # Post-Processing stage:
    # Apply Von Neumann Extractor
    post_processed_bit_string = von_neumann_extractor(bit_string)

    # Apply XOR Folding
    #folded_bit_string = xor_folding(post_processed_bit_string)

    aggressively_folded_bits = aggressive_xor_folding(post_processed_bit_string, num_passes=3)


    # Write the final bit string to a text file
    if TEST == 'SEQUENTIAL':
        with open('OUTPUT_SEQUENTIAL_TEST.txt', 'w') as textfile:
            textfile.write(aggressively_folded_bits)
        # textfile.write(folded_bit_string)
    else:
        with open('OUTPUT_RESTART_TEST.txt', 'w') as textfile:
            textfile.write(aggressively_folded_bits)
        # textfile.write(folded_bit_string)



    print(
        "Data saved as String Data File with Von Neumann Extraction, and XOR Folding: output_string_lfsr_von_neumann_xor.txt")
    print("Length of final processed bit string:", len(aggressively_folded_bits))

def sequentialTest():
    # Continuous period of operation
    meas = []
    for subkey in range(2):
        print(f'on subkey {subkey}')
        traces = capture_traces(subkey, 10000)
        meas.append(traces)
    TRNG(meas, 'SEQUENTIAL', 10000)

# Main:

TEST = 'SEQUENTIAL'

if TEST == 'SEQUENTIAL':
    # Measure the time for a single execution
    elapsed_time = timeit.timeit(lambda: sequentialTest(), number=1)
    print(f"Function completed in {elapsed_time} seconds")

else:
    measurements = []
    for sample in range(1000):
        spec_meas = []
        for subkey in range(2):
            print(f'on subkey {subkey}')
            traces = capture_traces(subkey, 10)
            spec_meas.append(traces)
        reset_target(scope)
        measurements.append(spec_meas)
    meas = extractMeas(measurements)
    # Measure the time for a single execution
    elapsed_time = timeit.timeit(lambda: TRNG(meas, 'RESTART', 10000), number=1)
    print(f"Function completed in {elapsed_time} seconds")






# In[35]


print(scope.adc.trig_count)


# In[ ]:


scope.dis()
target.dis()


# In[ ]: