import random
from agent_fable import Fable
from agent_neon import Neon
import chess

board = chess.Board()
fable = Fable()
neon = Neon()

while not board.is_game_over():
    moves = list(board.legal_moves)
    current = board.turn

    if (current == chess.WHITE):
        
        move = fable.get_moves(board)
        if(move in moves):
            board.push(move)

    if(current == chess.BLACK):
        move = neon.get_moves(board)
        if(move in moves):
            board.push(move)
    
    print(f'{board} \n')

print(board.result())