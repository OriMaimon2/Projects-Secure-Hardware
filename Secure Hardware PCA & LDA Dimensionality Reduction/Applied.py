import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
from tqdm import tqdm


TRACES = 4000
REPEATS = 100


def hamming_distance(num1, num2):
    # Ensure both strings are of the same length to avoid mismatches
    if len(num1) != len(num2):
        return len(num1)

    # XOR each character and count the differences
    distance = 0
    for a, b in zip(num1, num2):
        xor_result = ord(a) ^ ord(b)
        # Count the number of 1's in the binary representation of xor_result
        distance += bin(xor_result).count('1')

    return distance


def loadArray(subkey):
    return (np.load(f'3500x100/traces 3500x100/subkey_{subkey}.npy'))

def secLoadArray(subkey):
    return (np.load(f'3500x100/secret traces 3500x100/secret_subkey_{subkey}.npy'))

def rearranged(array, Nprofile=256):
    corArray = [[],[],[],[],[],[],[],[],[]]
    for p in range(Nprofile):
        label = hamming_weight(aes_sbox(p))
        for r in range(REPEATS):
            corArray[label].append(array[p][r])
    return corArray


def SNR(array):
    means = [np.mean(sublist, axis=0) for sublist in array]
    var_or_means = np.var(means,axis=0)

    vars = [np.var(sublist, axis=0) for sublist in array]
    mean_of_vars = np.mean(vars, axis=0)


    for k in range(len(mean_of_vars)):
        a = mean_of_vars[k]
        if a==0:

            mean_of_vars[k] = 0.000000000001


    return (var_or_means/mean_of_vars)

def LDA(array):
    means = [np.mean(sublist, axis=0) for sublist in array]  # array of mu_j - size 9 x 2000
    mu = np.mean(means, axis=0)  # array at size 1x2000


    Cw = np.zeros((TRACES, TRACES))
    Cb = np.zeros((TRACES, TRACES))

    for i in range(9):
        alpha_i = 1/9
        A_i = array[i]
        sigma_i = np.cov(A_i, rowvar=False)  # matrix at size 2000x2000
        mu_i = means[i]  # vector at size 1x1000
        Cw += alpha_i*sigma_i
        Cb += alpha_i*((mu_i - mu).T)*(mu_i - mu)

    C = np.linalg.pinv(Cw) @ Cb
    U, D, Vt = np.linalg.svd(C)  # make SVD decomposition
    Ureduced = U[:, 0]  # extract the first eigen vector (with the highest eigen value)
    return Ureduced

def PCA(array):
    means = np.mean(array, axis=1)
    A = np.array(means, dtype=np.float32)  # convert the list to a matrix using np
    # Now A is a matix so the rows are the leak for each y and the coulmns are the time line
    # We want dataset where each row is a variable and each column is an observation so:
    C = A.T
    C = np.cov(C)
    U, D, Vt = np.linalg.svd(C)  # make SVD decomposition
    Ureduced = U[:, 0]  # extract the first eigen vector (with the highest eigen value)
    return Ureduced

def leak(i):
    Array = loadArray(i)
    secArray = secLoadArray(i)

    # If you use the LDA method:
    #POIs = LDA(Array)

    # If you use the SNR method:

    SNRs = SNR(rearranged(Array))
    finalSNR = np.argmax(SNRs)
    POIs = np.zeros(TRACES)
    POIs[finalSNR] = 1


    traces = []
    sec_traces = []

    # Capture traces
    for y in range(256):
        y_traces = []
        sec_p_traces = []
        for meas in range(REPEATS):
            trace = Array[y, meas]
            sec_trace = secArray[y, meas]
            leakAtPOIs = np.dot(trace, POIs)
            secLeakAtPOIs = np.dot(sec_trace, POIs)
            y_traces.append(leakAtPOIs)
            sec_p_traces.append(secLeakAtPOIs)
        traces.append(y_traces)
        sec_traces.append(sec_p_traces)
    return traces, sec_traces

def GT(leakArray, secLeakArray, Nprofile = 256, Ntraces = 256, likelihood=0):
    Array = rearranged(leakArray, Nprofile)
    secArray = np.mean(secLeakArray, axis=1)
    # secArray = secLeakArray

    repeats = REPEATS
    tracesDist = []

    for y in range(9):
        y_leaks = Array[y]
        mu = np.mean(y_leaks)
        sigma = np.std(y_leaks)
        tracesDist.append((mu, sigma))


    probKeyArray = []
    for k in tqdm(range(256)):
        prob = 0
        epsilon = 0.00001
        for p in range(Ntraces):
            y = hamming_weight(aes_sbox(k ^ p))
            mu, sigma = tracesDist[y]
            """for t in range(repeats):
                L = secArray[p][t]
                prob += np.log(norm.pdf(L, mu, sigma) + epsilon)"""
            L = secArray[p]
            prob += np.log(norm.pdf(L, mu, sigma) + epsilon)


        probKeyArray.append(prob)

    if likelihood==0:
        return np.argsort(probKeyArray)[::-1]
    else:
        return np.sort(probKeyArray)[0]

def hamming_weight(n):
    return bin(n).count('1')


def aes_sbox(byte):
    # AES S-box, commonly used in byte substitution
    sbox = [
        # 0     1    2    3    4    5    6    7    8    9    A    B    C    D    E    F
        0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,  # 0x0
        0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,  # 0x1
        0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,  # 0x2
        0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,  # 0x3
        0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,  # 0x4
        0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,  # 0x5
        0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,  # 0x6
        0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,  # 0x7
        0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,  # 0x8
        0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,  # 0x9
        0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,  # 0xA
        0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,  # 0xB
        0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,  # 0xC
        0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,  # 0xD
        0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,  # 0xE
        0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16   # 0xF
    ]
    return sbox[byte]

def LR(leakArray, secLeakArray):
    # Array so the index is P and the value is L
    Array = np.mean(leakArray, axis=1)
    secArray = np.mean(secLeakArray, axis=1)

    Ntr = 256

    A = np.zeros((2,2))
    B = np.zeros((2,1))

    for y in range(256):
        P = hamming_weight(aes_sbox(y))
        A[0][0] += P^2
        A[0][1] += P
        B[0][0] += Array[y] * P
        B[1][0] += Array[y]
    A[1][0] = A[0][1]
    A[1][1] = 256

    C = np.linalg.pinv(A) @ B
    w = C[0][0]
    b = C[1][0]

    lossKeyArray = []
    for k in tqdm(range(256)):
        loss = 0
        for p in range(256):
            h = hamming_weight(aes_sbox(k ^ p))
            L_estimate = w*h + b
            L = secArray[p]
            loss += (L - L_estimate)**2
        lossKeyArray.append(loss)

    return np.argsort(lossKeyArray)

"""
# Section 2:
for i in tqdm(range(16)):
    Array = rearranged(loadArray(i))
    # SNR:
    SNRs = SNR(Array)
    finalSNR = np.argmax(SNRs)


    # LDA:
    LDAs = LDA(Array)
    finalLDA = np.argsort(LDAs)[:3]

    # PCA:
    PCAs = PCA(loadArray(i))
    finalPCA = np.argsort(PCAs)[:3] 

    print("For sub key", i, ":\n The POI that SNR give is:", finalSNR, "\n The 3 most significant POIs that LDA give is:", finalLDA, "\n The 3 most significant POIs that PCA give is:", finalPCA)

#PLOTTING

SNRs = SNR(rearranged(loadArray(0)))
LDAs = LDA(rearranged(loadArray(0)))
PCAs = PCA(loadArray(0))
plt.plot(SNRs)
plt.xlabel('Clock cycle')
plt.ylabel('POI likelihood')
plt.title('SNR - subkey 0')


plt.figure()
plt.plot(LDAs)
plt.xlabel('Clock cycle')
plt.ylabel('POI likelihood')
plt.title('LDA - subkey 0')


plt.figure()
plt.plot(PCAs)
plt.xlabel('Clock cycle')
plt.ylabel('POI likelihood')
plt.title('PCA - subkey 0')
plt.show()

"""

# Section 3:

GT_revKeys = [[],[],[],[],[],[],[],[],[],[]]
#LR_revKeys = [[],[],[],[],[],[],[],[],[],[]]
for i in range(16):

    traces, sec_traces = leak(i)
    GT_subKey_i = GT(traces, sec_traces)
    #LR_subKey_i = LR(traces, sec_traces)
    for j in range(10):
        GT_revKeys[j].append(chr(GT_subKey_i[j]))
        #LR_revKeys[j].append(chr(LR_subKey_i[j]))
for j in range(10):
    GT_revKeys[j] = ''.join(GT_revKeys[j])
    #LR_revKeys[j] = ''.join(LR_revKeys[j])

print("GT attack result:", GT_revKeys, "\n")
#print("LR attack result:", LR_revKeys, "\n")


# Section 4:
# If we select the GT profiling method:
correctKey = GT_revKeys[0]

J = 80

# The first graph:
GT_revKeys = [[] for _ in range(256//J + 1)]
GT_hdKeys = []
for i in range(16):
    traces, sec_traces = leak(i)
    for Nprofile in range(0, 256, J):
        print(Nprofile)
        GT_subKey_i = GT(traces, sec_traces, Nprofile=Nprofile)
        GT_revKeys[Nprofile//J].append(chr(GT_subKey_i[0]))

for Nprofile in range(0, 256, J):
    GT_revKeys[Nprofile//J] = ''.join(GT_revKeys[Nprofile//J])
    GT_hdKeys[Nprofile//J] = hamming_distance(GT_revKeys[Nprofile//J][0], correctKey)

plt.figure()
plt.plot(GT_hdKeys)
plt.xlabel('Amount of traces in the profiling stage')
plt.ylabel('HD')
plt.show()

# The second graph:
GT_guessedKeys = [[] for _ in range(256//J + 1)]
GT_hdKeys = []
for i in range(16):
    traces, sec_traces = leak(i)
    for Ntraces in range(0, 256, J):
        GT_subKey_i = GT(traces, sec_traces, Ntraces=Nprofile)
        GT_revKeys[Ntraces//J].append(chr(GT_subKey_i[0]))

for Ntraces in range(0, 256, J):
    GT_revKeys[Ntraces//J] = ''.join(GT_revKeys[Ntraces//J])
    GT_hdKeys[Ntraces//J] = hamming_distance(GT_revKeys[Ntraces//J][0], correctKey)

plt.figure()
plt.plot(GT_hdKeys)
plt.xlabel('Amount of traces in the attacking stage')
plt.ylabel('HD')
plt.show()

# The third graph:
GT_guessedKeys = [[] for _ in range(256//J + 1)]
GT_likelihoodKeys = [1 for _ in range(256//J + 1)]
for i in range(J):
    traces, sec_traces = leak(i)
    for Ntraces in range(0, 256, J):
        GT_subKey_i = GT(traces, sec_traces, Ntraces, likelihood=1)
        GT_likelihoodKeys[Ntraces//J] = GT_likelihoodKeys[Ntraces//J] * GT_subKey_i


plt.figure()
plt.plot(GT_likelihoodKeys)
plt.xlabel('Amount of traces in the attacking stage')
plt.ylabel('HD')

plt.show()