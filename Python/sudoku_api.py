import ctypes
import pathlib

libname = "sudoku_lib.dll"
lib_path = pathlib.Path(__file__).with_name(libname)
lib = ctypes.CDLL(str(lib_path))

lib.makeSudoku.argtypes = [ctypes.c_int, ctypes.c_int,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.c_int]
lib.makeSudoku.restype  = ctypes.c_int

lib.solveSudoku.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
lib.solveSudoku.restype  = ctypes.c_int

lib.checkSudoku.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
lib.checkSudoku.restype  = ctypes.c_int

lib.isSafe.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int, ctypes.c_int]
lib.isSafe.restype = ctypes.c_int

def make(size: int, holes: int, seed: int = 0) -> list[int]:
    n = size * size
    fixed = (ctypes.c_int * n)()
    out   = (ctypes.c_int * n)()
    lib.makeSudoku(size, holes, fixed, out, seed)
    return list(out)

def solve(board: list[int]) -> list[int] | None:
    size = int(len(board)**0.5)
    src = (ctypes.c_int * len(board))(*board)
    dst = (ctypes.c_int * len(board))()
    ok = lib.solveSudoku(size, src, dst)
    return list(dst) if ok else None

def check(board: list[int]) -> bool:
    size = int(len(board)**0.5)
    src = (ctypes.c_int * len(board))(*board)
    return bool(lib.checkSudoku(size, src))

def isSafe(board: list[int], size: int, block: int, row: int, col: int, num: int) -> bool:
     arr = (ctypes.c_int * len(board))(*board)
     return bool(lib.isSafe(size, block, arr, row, col, num))
