import asyncio

from sqlalchemy import select

from app.db.engine import SessionMaker, engine
from app.db.base import Base
from app.db.models import Admin, Service, ServiceCategory


async def seed() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    data = [
        ServiceCategory(name_ru="Техобслуживание", name_ua="Техобслуговування"),
        ServiceCategory(name_ru="Ремонт", name_ua="Ремонт"),
        ServiceCategory(name_ru="Шиномонтаж", name_ua="Шиномонтаж"),
        ServiceCategory(name_ru="Диагностика", name_ua="Діагностика"),
        ServiceCategory(name_ru="Кузовной ремонт", name_ua="Кузовний ремонт"),
        ServiceCategory(name_ru="Мойка", name_ua="Мийка"),
    ]

    services = [
        (1, "Замена масла", "Заміна оливи", 500, 800, 30),
        (1, "Замена фильтров", "Заміна фільтрів", 400, 600, 45),
        (1, "Замена свечей", "Заміна свічок", 300, 500, 30),
        (2, "Ремонт подвески", "Ремонт підвіски", 1500, 5000, 120),
        (2, "Ремонт тормозов", "Ремонт гальм", 800, 2000, 60),
        (2, "Ремонт двигателя", "Ремонт двигуна", 3000, 15000, 180),
        (3, "Шиномонтаж 4 колеса", "Шиномонтаж 4 колеса", 400, 600, 40),
        (3, "Балансировка", "Балансування", 200, 300, 20),
        (3, "Сезонная замена", "Сезонна заміна", 500, 800, 60),
        (4, "Компьютерная диагностика", "Комп'ютерна діагностика", 300, 500, 30),
        (4, "Проверка ходовой", "Перевірка ходової", 200, 400, 20),
        (5, "Удаление вмятин", "Видалення вм'ятин", 1000, 3000, 90),
        (5, "Покраска элемента", "Фарбування елемента", 2000, 6000, 120),
        (6, "Кузовная мойка", "Кузовна мийка", 150, 250, 20),
        (6, "Полная мойка", "Повна мийка", 250, 400, 40),
        (6, "Химчистка салона", "Хімчистка салону", 1000, 2500, 90),
    ]

    async with SessionMaker() as session:
        existing = (await session.execute(select(ServiceCategory))).scalars().all()
        if existing:
            print("Категории уже есть — пропускаем seed. Удалите таблицы для повторного заполнения.")
            return

        for cat in data:
            session.add(cat)
        await session.flush()

        for cat_id, name_ru, name_ua, p_from, p_to, dur in services:
            session.add(Service(
                category_id=cat_id,
                name_ru=name_ru,
                name_ua=name_ua,
                price_from=p_from,
                price_to=p_to,
                duration_min=dur,
            ))

        session.add(Admin(telegram_id=5640778005, role="superadmin"))

        await session.commit()

    print("✅ Демо-данные добавлены. Не забудьте задать реальный admin telegram_id.")


if __name__ == "__main__":
    asyncio.run(seed())
