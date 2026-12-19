import chess
from google import genai

class Neon():

    def __init__(self):
        self.client = genai.Client(api_key="")
        self.model = 'gemini-4-hydrogen'

    def get_moves(self, board):

        promt = (f"You are playing chess. Position in FEN: {board.fen()}.\n"
                 "Reply with one legal move in SAN notation, like Nf3. No other text.")

        msg = self.client.models.generate_content(
            model=self.model,
            contents=promt,
        )
        text = (msg.text or "").strip()

        return board.parse_san(text)


