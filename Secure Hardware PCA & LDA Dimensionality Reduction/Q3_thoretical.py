import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
from tqdm import tqdm

def higherDim(array):
    for l in range(5):
        for p in range(4):
            x = array[l][p][0]
            y = array[l][p][1]
            array[l][p] = [x, y, x**2, y**2]  # Ensure each sublist has exactly 4 elements

    return array






def LDA(array):
    means = np.mean(array, axis=1)  # array of mu_j - size 256 x 1000
    mu = np.mean(means, axis=0) # array at size 1x1000

    A = np.array(array, dtype=np.float32)  # convert the list to a matrix using np
    # Now A is a matix so the rows are the leaks for each y and the coulmns are the time line

    Cw = np.zeros((4, 4))
    Cb = np.zeros((4, 4))

    for i in range(5):
        alpha_i = 1/5
        sigma_i = np.cov(A[i, :], rowvar=False)  # matrix at size 1000x1000
        mu_i = means[i]  # vector at size 1x1000
        Cw += alpha_i*sigma_i
        Cb += alpha_i*((mu_i - mu).T)*(mu_i - mu)

    C = np.linalg.pinv(Cw) @ Cb
    U, D, Vt = np.linalg.svd(C)  # make SVD decomposition
    Ureduced = U[:, 0]  # extract the first eigen vector (with the highest eigen value)
    print("Linear transform for LDA: ",Ureduced)
    return Ureduced


def leak(Array):

    POIs = LDA(Array)


    repeats = 4
    traces = []

    # Capture traces
    for y in range(5):
        y_traces = []
        for meas in range(repeats):
            trace = Array[y][meas]
            leakAtPOIs = np.dot(trace, POIs)
            y_traces.append(leakAtPOIs)
        traces.append(y_traces)
    return traces


Array = [[[0,0], [-0.04,0.01], [-0.03,-0.02], [0.05,-0.04]],
         [[0.77,0,77], [0,79,0.76],[0.74,0.75],[0.8,0.77]],
         [[0.75, -0.80],[0.74, -0.79],[0.71, -0.74],[0.75, -0.77]],
         [[-0.71, -0.73],[-0.77, -0.80],[-0.75, -0.75],[-0.78, -0.78]],
         [[-0.77, 0.72],[-0.76, 0.79],[-0.78, 0.71],[-0.79, 0.80]]] # 5 labels, 4 points each


Leak = leak(higherDim(Array))
# Flatten the array for x coordinates
x_coords = [value for sublist in Leak for value in sublist]

# Create corresponding colors for each sublist
colors = []
for i in range(len(Leak)):
    colors += [i] * len(Leak[i])  # Assign a distinct color index to each group of points

# Convert colors to actual colormap values
colormap = plt.cm.get_cmap('viridis', len(Leak))  # Use 'viridis' colormap

# Plot the points
plt.scatter(x_coords, [0]*len(x_coords), c=colors, cmap=colormap, s=20)  # s is for size of points
plt.yticks([])  # Remove y-axis ticks since it's a 1D plot
plt.xlabel("X Coordinates (values)")
plt.title("1D Plot of Points Color-Coded by Sublist")
plt.colorbar(label='Sublist index')  # Add a color bar for reference

plt.show()


