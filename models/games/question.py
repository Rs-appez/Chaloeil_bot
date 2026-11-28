import random

import httpx
from nextcord import Member, TextChannel
from nextcord.threads import Thread

import config
from models.games.answer import Answer
from views.games.answerView import AnswerView


class Question:
    api_url = config.BACKEND_URL + "question/questions/"
    qoth_url = config.BACKEND_URL + "question/qotd/"
    qotd_standalone_url = config.BACKEND_URL + "question/qotd-standalone/"

    headers = {"Authorization": config.BACKEND_TOKEN}

    _client = None

    @classmethod
    async def get_client(cls):
        if cls._client is None:
            cls._client = httpx.AsyncClient(timeout=30.0, follow_redirects=True)
        return cls._client

    @classmethod
    async def close_client(cls):
        if cls._client is not None:
            await cls._client.aclose()
            cls._client = None

    def __init__(self, json) -> None:
        self.id = json["id"]
        self.question = json["question_text"]
        self.answers = [Answer(a) for a in json["answers"]]
        self.level = json["level"]
        self.cat = json["categories"]
        self.image_url = json["image_url"]
        self.shuffle_answers = json["shuffle_answers"]

    @staticmethod
    async def get_question(
        number, level=None, cat=None, id_range=None, event=False
    ) -> list["Question"] | None:
        client = await Question.get_client()
        req = await client.get(
            Question.api_url + "random_question",
            params={
                "level": level,
                "category": cat,
                "number": number,
                "id_range": id_range,
                "event": event,
            },
            headers=Question.headers,
        )

        if req.status_code == 200:
            if number == 1:
                return [Question(req.json()[0])]
            else:
                return [Question(q) for q in req.json()]
        else:
            return None

    @staticmethod
    async def get_questions_of_the_day(
        player_id: int,
    ) -> tuple[list["Question"], int] | None:
        client = await Question.get_client()
        req = await client.get(
            Question.qoth_url + f"qotd?player={player_id}",
            headers=Question.headers,
        )

        if req.status_code == 200:
            return (
                [Question(q["question"]) for q in req.json()["questions"]],
                req.json()["id"],
            )

        else:
            return None

    @staticmethod
    async def generate_questions_of_the_day():
        client = await Question.get_client()
        req = await client.post(
            Question.qoth_url + "generate_qotd/",
            headers=Question.headers,
        )

        data = req.json()

        if req.status_code == 201:
            return data["daily_message"]
        return False

    def get_answers(self):
        answers = self.answers
        if self.shuffle_answers:
            random.shuffle(answers)

        return answers

    def get_good_answers(self):
        return [a.answer_text for a in self.answers if a.is_correct]

    async def ask_standalone(self, player: Member, channel: TextChannel | Thread):

        question_msg = f"‎ ‎\n{self.question}\n‎ ‎"

        if self.image_url:
            _ = await channel.send(self.image_url)

        _ = await channel.send(
            content=question_msg,
            view=AnswerView(question=self, player=player),
        )

    async def flag(self, player_id: int):
        client = await Question.get_client()
        req = await client.post(
            Question.api_url + f"{self.id}/flag_for_review/",
            headers=Question.headers,
            json={"player_id": player_id},
        )

        return req.status_code == 200

    @staticmethod
    async def create_standalone_qotd(categories="") -> "Question | None":
        client = await Question.get_client()
        req = await client.post(
            Question.qotd_standalone_url + "create_standalone_qotd/",
            headers=Question.headers,
            json={"category": categories},
        )

        if req.status_code == 201:
            return Question(req.json()["question"])

        return None
