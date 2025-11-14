#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <windows.h>   
#include <string.h>

#ifdef __cplusplus
extern "C" {
#endif

#ifdef _WIN32
#  define API __declspec(dllexport)
#else
#  define API
#endif

API int makeSudoku(int SIZE, int holes, int *fixed, int *out, int seed);
API int solveSudoku(int SIZE, const int *board, int *solution);
API int checkSudoku(int SIZE, const int *board);
API int isSafe(int SIZE, int BLOCK, int M[SIZE][SIZE], int row, int col, int num);
int countSolutions(int SIZE, int BLOCK, int M[SIZE][SIZE], int row, int col, int *counter);
int hasUniqueSolution(int SIZE, int BLOCK, int M[SIZE][SIZE]);
void removeNumbersUnique(int SIZE, int BLOCK, int M[SIZE][SIZE], int emptyCells);

#ifdef __cplusplus
}
#endif


static void copyBoard(int SIZE, int dst[SIZE][SIZE], int src[SIZE][SIZE]){
    memcpy(dst, src, SIZE*SIZE*sizeof(int));
}


int HorizontalTrack(int SIZE, int M[SIZE][SIZE], int num, int row){
    for(int i = 0; i < SIZE; i++){
        if(M[row][i] == num) return 1;
    }
    return 0;
}

int VerticalTrack(int SIZE, int M[SIZE][SIZE], int num, int col){
    for(int i = 0; i < SIZE; i++){
        if(M[i][col] == num) return 1;
    }
    return 0;
}

int RoundTrack(int SIZE, int BLOCK, int M[SIZE][SIZE], int row, int col, int num){
    int startRow = (row / BLOCK) * BLOCK;
    int startCol = (col / BLOCK) * BLOCK;
    for(int i = startRow; i < startRow + BLOCK; i++){
        for(int j = startCol; j < startCol + BLOCK; j++){
            if(M[i][j] == num) return 1;
        }
    }
    return 0;
}

int RoundNumbers(int SIZE, int BLOCK, int M[SIZE][SIZE], int row, int col){
    int startRow = (row / BLOCK) * BLOCK;
    int startCol = (col / BLOCK) * BLOCK;
    int count = 0;

    for(int i = startRow; i < startRow + BLOCK; i++){
        for(int j = startCol; j < startCol + BLOCK; j++){
            if(M[i][j] != 0) count++;
        }
    }
    return (count <= 1) ? 1 : 0;
}

void shuffle(int *arr, int size){
    for(int i = size - 1; i > 0; i--){
        int j = rand() % (i + 1);
        int temp = arr[i];
        arr[i] = arr[j];
        arr[j] = temp;
    }
}

void fillDiagonalBlock(int SIZE, int BLOCK, int M[SIZE][SIZE], int start){
    int numbers[SIZE];
    for(int i = 0; i < SIZE; i++) numbers[i] = i + 1;
    shuffle(numbers, SIZE);
    int idx = 0;
    for(int i = start; i < start + BLOCK; i++){
        for(int j = start; j < start + BLOCK; j++){
            M[i][j] = numbers[idx++];
        }
    }
}

int mechanica(int SIZE, int BLOCK, int M[SIZE][SIZE], int row, int col){
    if(row == SIZE) return 1;

    int nextRow = (col == SIZE - 1) ? row + 1 : row;
    int nextCol = (col == SIZE - 1) ? 0 : col + 1;

    if(M[row][col] != 0)
        return mechanica(SIZE, BLOCK, M, nextRow, nextCol);

    int numbers[SIZE];
    for(int i = 0; i < SIZE; i++) numbers[i] = i + 1;
    shuffle(numbers, SIZE);

    for(int i = 0; i < SIZE; i++){
        int num = numbers[i];
        if(isSafe(SIZE, BLOCK, M, row, col, num)){
            M[row][col] = num;
            if(mechanica(SIZE, BLOCK, M, nextRow, nextCol)) return 1;
            M[row][col] = 0;
        }
    }
    return 0;
}

void removeNumbersUnique(int SIZE, int BLOCK, int M[SIZE][SIZE], int emptyCells){
    int order[SIZE*SIZE];
    for(int i=0;i<SIZE*SIZE;i++) order[i]=i;
    int removed = 0;
    int tempBoard[SIZE][SIZE];
    while(removed < emptyCells){          
        for(int i=SIZE*SIZE-1;i>0;i--){
            int j=rand()%(i+1), t=order[i]; order[i]=order[j]; order[j]=t;
        }
        int ok = 0;                       
        for(int k=0; k<SIZE*SIZE && removed<emptyCells; k++){
            int r = order[k]/SIZE;
            int c = order[k]%SIZE;
            if(M[r][c]==0) continue;

            int temp = M[r][c];
            M[r][c] = 0;
            copyBoard(SIZE, tempBoard, M);
            int cnt = 0;
            countSolutions(SIZE, BLOCK, tempBoard, 0, 0, &cnt);
            if(cnt == 1){
                removed++; ok = 1;           
            } else {
                M[r][c] = temp;             
            }
        }
        if(!ok) break;                       
    }
}


API int makeSudoku(int SIZE, int holes, int *fixed, int *out, int seed){
    if(seed) srand((unsigned)seed);
    else     srand((unsigned)time(NULL));
    if (SIZE != 4 && SIZE != 9 && SIZE != 16) return 1;
    int BLOCK = (SIZE == 4 ? 2 : SIZE == 9 ? 3 : 4);

    int (*M)[SIZE] = calloc(SIZE, sizeof(*M));
    if (!M) return 1;

    int attempts = 0;
    while(attempts < 5){          
        for(int i = 0; i < SIZE; i += BLOCK)
            fillDiagonalBlock(SIZE, BLOCK, M, i);
        if(mechanica(SIZE, BLOCK, M, 0, 0)) break;
        attempts++;
    }
    if(attempts == 5){ free(M); return 1; }

    removeNumbersUnique(SIZE, BLOCK, M, holes);

    for(int i=0;i<SIZE*SIZE;i++){
        fixed[i] = (M[i/SIZE][i%SIZE] != 0);
        out[i]   = M[i/SIZE][i%SIZE];
    }
    free(M);
    return 0;
}

int countSolutions(int SIZE, int BLOCK, int M[SIZE][SIZE], int row, int col, int *cnt){
    if(row == SIZE){ (*cnt)++; return (*cnt >= 2); }  
    int nextRow = (col == SIZE-1) ? row+1 : row;
    int nextCol = (col == SIZE-1) ? 0   : col+1;
    if(M[row][col] != 0) return countSolutions(SIZE, BLOCK, M, nextRow, nextCol, cnt);
    for(int num=1; num<=SIZE; num++){
        if(isSafe(SIZE, BLOCK, M, row, col, num)){
            M[row][col] = num;
            if(countSolutions(SIZE, BLOCK, M, nextRow, nextCol, cnt)) return 1;
            M[row][col] = 0;
        }
    }
    return 0;
}

int hasUniqueSolution(int SIZE, int BLOCK, int M[SIZE][SIZE]){
    int counter = 0;
    countSolutions(SIZE, BLOCK, M, 0, 0, &counter);
    return counter == 1;
}

API int solveSudoku(int SIZE, const int *board, int *solution){
    if(SIZE != 4 && SIZE != 9 && SIZE != 16) return 0;
    int BLOCK = (SIZE == 4 ? 2 : SIZE == 9 ? 3 : 4);
    int (*work)[SIZE] = calloc(SIZE, sizeof(*work));
    if(!work) return 0;
    for(int i = 0; i < SIZE; i++){
        for(int j = 0; j < SIZE; j++){
            work[i][j] = board[i*SIZE + j];
        }
    }
    int ok = mechanica(SIZE, BLOCK, work, 0, 0);
    if(ok){
        for(int i = 0; i < SIZE; i++){
            for(int j = 0; j < SIZE; j++){
                solution[i*SIZE + j] = work[i][j];
            }
        }
    }
    free(work);
    return ok;
}

API int checkSudoku(int SIZE, const int *board) {
    int BLOCK = (SIZE == 4 ? 2 : SIZE == 9 ? 3 : 4);
    int (*M)[SIZE] = calloc(SIZE, sizeof(*M));
    if (!M) return 0;
    for(int r = 0; r < SIZE; r++)
        for(int c = 0; c < SIZE; c++)
            M[r][c] = board[r*SIZE + c];

    for(int r = 0; r < SIZE; r++){
        for(int c = 0; c < SIZE; c++){
            int num = M[r][c];
            if(num == 0) continue;
            M[r][c] = 0;
            if(!isSafe(SIZE, BLOCK, M, r, c, num)){
                M[r][c] = num;
                return 0;
            }
            M[r][c] = num;
        }
    }
    free(M);
    return 1;
}

API int isSafe(int SIZE, int BLOCK, int M[SIZE][SIZE], int row, int col, int num){
    return !HorizontalTrack(SIZE, M, num, row)
        && !VerticalTrack(SIZE, M, num, col)
        && !RoundTrack(SIZE, BLOCK, M, row, col, num);
}