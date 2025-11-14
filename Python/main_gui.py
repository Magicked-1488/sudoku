from sudoku_api import make, solve, check, isSafe
from tkinter import simpledialog, messagebox
from functools import partial
import tkinter as tk
import time, random  

entries      = []          
win          = None
size         = 0
board        = []          
fixed        = []          
hints_left   = 3
hinted_cells = []       
board_curr   = []
click_count  = 0



def block_key(event):
    return "break"


def make_safe(size, holes):
    return make(size, holes)


def read_board(entries, size):
    board = [0] * (size * size)
    for i in range(size):
        for j in range(size):
            val = entries[i][j].get()
            if val.isdigit():
                board[i*size + j] = int(val)
            else:
                board[i*size + j] = 0
    return board


def write_board(entries, board, fixed, size):
    for i in range(size):
        for j in range(size):
            idx = i * size + j
            val = board[idx]
            e = entries[i][j]

            e.config(state="normal", fg="black", bg="white")
            e.delete(0, tk.END)
            e.unbind("<Key>")

            if val != 0:
                e.insert(0, str(val))
                if fixed[idx] == 1:
                    e.config(fg="blue", bg="#d9eaff")
                    e.bind("<Key>", block_key)


def live_check(r, c, var):
    raw = var.get().strip() 
    e   = entries[r][c]
    if raw == '':
        e.config(bg='white')
        board[r*size+c] = 0
        return
    if not raw.isdigit():
        e.config(bg='red')
        return
    val = int(raw)
    if val > size or val < 1:
        e.config(bg='red')
        return
    board[r*size+c] = val


def new_game():
    global hints_left, hinted_cells, board, fixed, click_count
    click_count += 1
    holes_min = define_holes(size)
    board = make(size, holes_min, click_count)
    fixed = [1 if val != 0 else 0 for val in board]
    write_board(entries, board, fixed, size)


def give_hint(entries, size):
    global hints_left
    if hints_left <= 0:
        messagebox.showinfo("Подсказка", "Подсказки закончились!")
        return
    solved = solve(board)
    if not solved:
        messagebox.showerror("Ошибка", "Не удалось найти решение.")
        return
    empty = []
    for r in range(size):
        for c in range(size):
            if board[r*size + c] == 0:
                empty.append([r, c])
    if len(empty) == 0:
        messagebox.showinfo("Подсказка", "Нет пустых клеток!")
        return
    correct_cell = random.choice(empty)
    print(correct_cell)
    correct_val = solved[correct_cell[0]*size + correct_cell[1]]
    entries[correct_cell[0]][correct_cell[1]].delete(0, tk.END)
    entries[correct_cell[0]][correct_cell[1]].insert(0, str(correct_val))
    entries[correct_cell[0]][correct_cell[1]].config(bg="yellow")
    hints_left -= 1
    messagebox.showinfo("Подсказка",
                        f"Клетка ({correct_cell[0]+1}, {correct_cell[1]+1}) = {correct_val}\n"
                        f"Осталось подсказок: {hints_left}")
    

def define_size():
    root = tk.Tk()
    root.withdraw()
    valid_sizes = [4, 9, 16]
    while True:
        size = simpledialog.askinteger(
            "Размер судоку", 
            "Введите размер (4, 9, 16):"
        )
        if size is None:
            print("Выбор отменён")
            root.destroy()
            exit()
        if size in valid_sizes:
            break
        else:
            messagebox.showerror("Ошибка", f"Неверный размер! Нужно выбрать: {valid_sizes}")

    root.destroy()
    return size


def define_holes(size):
    if size == 4:
        return 5
    elif size == 9:
        return 40
    else:
        return 100


def solve_sudoku(entries, size):
    for r in range(size):
        for c in range(size):
            if fixed[r*size+c] == 0:
                board[r*size+c] = 0
    solved = solve(board)
    if solved:
        write_board(entries, solved, fixed, size)
    else:
        messagebox.showerror("Ошибка", "Решение не найдено!")


def check_sudoku(entries, size, fixed):
    fixed = list(fixed)
    board = read_board(entries, size)
    block = int(size ** 0.5)
    incorrect = False
    for r in range(size):
        for c in range(size):
            idx = r * size + c
            e = entries[r][c]
            if fixed[idx] == 1:
                e.config(fg="blue", bg="#d9eaff")
                e.bind("<Key>", block_key)
            else:
                e.unbind("<Key>")
    for r in range(size):
        for c in range(size):
            idx = r * size + c
            val = board[idx]
            if val != 0 and fixed[idx] == 0:
                board[idx] = 0
                if not isSafe(board, size, block, r, c, val):
                    entries[r][c].config(bg="red")
                    incorrect = True
                board[idx] = val

    if not incorrect and all(val != 0 for val in board):
        messagebox.showinfo("Проверка", "Все клетки верны!")
    elif incorrect:
        messagebox.showwarning("Проверка", "Есть неверные клетки!")
    else:
        messagebox.showinfo("Проверка", "Пустые клетки ещё остались.")

   
def main_win(size, board, fixed):
    global entries, win
    win = tk.Tk()
    win.title("Sudoku")

    cells_per_block = int(size**0.5)
    relief_w  = {4: 2, 9: 3, 16: 1}.get(size, 1)
    min_cell  = {4: 60, 9: 50, 16: 40}.get(size, 40)
    font_size = {4: 12, 9: 14, 16: 10}.get(size, 10)

    container = tk.Frame(win)
    container.pack(fill='both', expand=True, padx=5, pady=5)
    for i in range(cells_per_block):
        container.grid_rowconfigure(i, weight=1)
        container.grid_columnconfigure(i, weight=1)

    entries = [[None]*size for _ in range(size)]
    for bi in range(cells_per_block):
        for bj in range(cells_per_block):
            blk = tk.Frame(container, bg='#404040', bd=relief_w)
            blk.grid(row=bi, column=bj, sticky='nsew', padx=relief_w, pady=relief_w)
            for di in range(cells_per_block):
                for dj in range(cells_per_block):
                    
                    i = bi*cells_per_block + di
                    j = bj*cells_per_block + dj
                    e = tk.Entry(blk, width=3, justify='center',
                                 font=('Arial', font_size), highlightthickness=0, bd=0)
                    e.grid(row=di, column=dj, sticky='nsew', padx=1, pady=1)
                    var = tk.StringVar()
                    e.config(textvariable=var)
                    var.trace_add('write', lambda *_, ii=i, jj=j, v=var: live_check(ii, jj, v))
                    blk.grid_rowconfigure(di, weight=1, minsize=min_cell)
                    blk.grid_columnconfigure(dj, weight=1, minsize=min_cell)
                    entries[i][j] = e

    write_board(entries, board, fixed, size)
    btn_frame = tk.Frame(win)
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Проверить", command=lambda: check_sudoku(entries, size, globals()['fixed'])).grid(row=0, column=0, padx=5)
    tk.Button(btn_frame, text="Решить",   command=lambda: solve_sudoku(entries, size)).grid(row=0, column=1, padx=5)
    tk.Button(btn_frame, text="Новая игра", command=new_game).grid(row=0, column=2, padx=5)
    btn_hint = tk.Button(btn_frame, text="Подсказка", command=lambda: give_hint(entries, size))
    btn_hint.grid(row=0, column=3, padx=5)
    win.mainloop()

        
size = define_size()
holes = define_holes(size)
board = make_safe(size, holes)
fixed = [1 if val != 0 else 0 for val in board]

main_win(size, board, fixed)



                
