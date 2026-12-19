import chess
import re
import sys

import anthropic 

messages = []

class Fable:

    def __init__(self):
        self.client = anthropic.Anthropic()
        self.model = 'claude-fable-5'

    def get_moves(self, board):
        
        promt = (f"You are playing chess. Position in FEN: {board.fen()}.\n"
                 "Reply with one legal move in SAN notation, like Nf3. No other text.")
        
        msg = self.client.messages.create(
            model=self.model,
            max_tokens=100,
            messages=[{'role': 'user', 'content': promt}],
        )

        text = "".join(b.text for b in msg.content if b.type == "text").strip()
        return board.parse_san(text)

    

    
        

