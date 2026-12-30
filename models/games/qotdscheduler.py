from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from .question import Question
from config import EVENT_ROLE_ID


class QOTDScheduler:
    def __init__(self, bot):
        self.bot = bot
        self.scheduler = AsyncIOScheduler()
        self.__init_schedule()
        self.__add_job()

    def start(self):
        self.scheduler.start()

    def __init_schedule(self):
        job_default = {
            "coalesce": True,
            "max_instances": 3,
            "misfire_grace_time": 120,
        }
        self.scheduler.configure(
            job_defaults=job_default,
            timezone="Europe/Brussels",
        )

    def __add_job(self):
        # self.scheduler.add_job(
        #     self.__create_qotd,
        #     CronTrigger(hour=8, minute=0),
        #     id="create_qotd",
        # )
        pass

    async def __create_qotd(self):
        daily_message = await Question.generate_questions_of_the_day()
        if daily_message:
            await self.bot.channel_announce.send(f"<@&{EVENT_ROLE_ID}> {daily_message}")
        else:
            print("Failed to generate questions of the day")
