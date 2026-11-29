from pathlib import Path
import numpy as np
import rasterio

from d8 import read_DEM, D8_flowdir

DATA = Path(__file__).parent / "data"


def compute_test_flowdir():
    dem, dx, dy, mask_nodata = read_DEM(DATA / "dem_test.tif")
    return D8_flowdir(dem, dx, dy, mask_nodata)

def test_read_dem_nodata_mask_matches_reference():
    tested_mask = read_DEM(DATA / "dem_test.tif")[3]
    expected_mask = np.zeros((10,10), dtype=bool)
    expected_mask[6,1] = True
    np.testing.assert_array_equal(tested_mask, expected_mask)

def test_flowdir_matches_reference():
    with rasterio.open(DATA / "d8_attendu.tif") as ref:
        expected = ref.read(1)
    np.testing.assert_array_equal(compute_test_flowdir(), expected)


def test_nodata_cell_is_flagged():
    assert compute_test_flowdir()[6, 1] == -1


def test_pit_and_outlet_have_no_direction():
    fd = compute_test_flowdir()
    assert fd[2, 7] == 0     # cuvette
    assert fd[9, 4] == 0     # exutoire


def test_neighbour_avoids_nodata():
    assert compute_test_flowdir()[5, 0] == 1   # vers l'est, pas vers le NoData

def test_diagonal_distance_is_weighted():
    dem = np.array([[100, 100, 100],
                    [100, 100,  90],
                    [100, 100,  88]], dtype=float)
    mask = np.zeros(dem.shape, dtype=bool)
    fd = D8_flowdir(dem, 10.0, 10.0, mask)
    assert fd[1, 1] == 1   # E (pente 1.0) bat SE (12 / 14.14 = 0.85)