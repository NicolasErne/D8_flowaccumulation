import rasterio
import numpy as np
import matplotlib.pyplot as plt

#flow direction
def read_DEM(path):
    """
    :param path: DEM file path (.tif)
    :return: dem_read : read DEM file ready to be processed.
    dx_read : pixel width.
    dy_read : pixel height.
    mask_nodata : mask attributed to empty values
    """
    with rasterio.open(path) as src:
        dem_read= src.read(1, masked=True).astype(np.float32)
        dx_read, dy_read = src.res
        mask_nodata = np.ma.getmaskarray(dem_read)  # array booléen normal
        dem_values = dem_read.filled(np.nan)  # array numpy normal, NaN au NoData
        print(src.nodata, np.argwhere(mask_nodata))  # → -9999.0 [[6 1]]
        return dem_values, dx_read, dy_read, mask_nodata
def D8_flowdir(DEM,dx, dy, mask_nodata) :
    """
    Computes the flow direction based on a dem from the read_DEM func.
    :param DEM: entry DEM SwissALTI3D
    :param dx: pixel's width
    :param dy: pixel's height

    :return: numpy array showing flow direction based on the ESRI encoding
    """
    flow_dir = np.full(DEM.shape, -99)
    l, c = DEM.shape
    x_offsets = np.array([-1, -1, 0, 1, 1, 1, 0, -1])
    y_offsets = np.array([0, 1, 1, 1, 0, -1, -1, -1])
    dd = np.sqrt(dx**2 + dy**2)
    distances = np.array([dy, dd, dx, dd, dy, dd, dx, dd])
    dirmap = [64, 128, 1,  2,  4,  8, 16, 32]

    for i in range(l) :
        for j in range(c):
            if mask_nodata[i,j]:
                flow_dir[i,j] = -1
                continue

            elev = DEM[i,j]
            max_slope = 0.0
            flow_dir[i,j] = 0

            for k in range(8):
                row = i + x_offsets[k]
                #print(row, elev)
                col = j + y_offsets[k]
                #print(col, elev)
                if row < 0 or row >= l or col < 0 or col >= c:
                    # out of bounds, skip
                    continue
                if mask_nodata[row, col]:
                    continue
                distance = distances[k]

                slope =  (elev - DEM[row, col]) / distance

                if slope > max_slope :
                    max_slope = slope
                    flow_dir[i,j] = dirmap[k]
    return flow_dir
def plot_flowdir(dem) :
    """
    plots the dem flow direction raster, if the raster is bigger than (10,10) the flow direction is not shown.
    :param dem: dem array from D8_flowdir func.
    :return: none
    """
    fig, ax = plt.subplots()
    l, c = dem.shape
    s = 0.40
    style = dict(head_width=0.15, head_length=0.15,
                 length_includes_head=True, color="k")
    if dem.size <= 100 :
        for i in range(l):
            for j in range(c):
                if dem[i, j] == 1:
                    ax.arrow(j, i, 1*s, 0, **style)
                elif dem[i, j] == 2:
                    ax.arrow(j, i, 1*s, 1*s, **style)
                elif dem[i, j] == 4:
                    ax.arrow(j, i, 0, 1*s, **style)
                elif dem[i, j] == 8:
                    ax.arrow(j, i, -1*s, 1*s, **style)
                elif dem[i, j] == 16:
                    ax.arrow(j, i, -1*s, 0, **style)
                elif dem[i, j] == 32:
                    ax.arrow(j, i, -1*s, -1*s, **style)
                elif dem[i, j] == 64:
                    ax.arrow(j, i, 0, -1*s, **style)
                elif dem[i, j] == 128:
                    ax.arrow(j, i, 1*s, -1*s, **style)
                elif dem[i, j] == -1:
                    ax.annotate("NoData", (j, i), ha="center", va="center", fontsize=7)
                elif dem[i,j] == 0:
                    ax.scatter(j,i, s=5, color="r", label ="Outlet")
                    fig.legend()
        im = ax.imshow(dem, cmap="terrain")
        fig.colorbar(im, ax=ax, label="Code D8")
        plt.show()
    else :
        im = ax.imshow(dem, cmap="terrain")
        fig.colorbar(im, ax=ax, label="Code D8")
        plt.show()
    return
#flow accumulation


if __name__ == "__main__":
    dem_path = "temp_data/dem_test.tif"
    dem_values, dx_dem, dy_dem, dem_mask = read_DEM(dem_path)
    flowdir_map1 = D8_flowdir(dem_values, dx_dem, dy_dem, dem_mask)
    print(flowdir_map1)
    flowdir_plot1 = plot_flowdir(flowdir_map1)








