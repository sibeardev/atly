import asyncio
import datetime
import json
import uuid
from decimal import Decimal
from pathlib import Path

from src.db.database import async_session
from src.db.models import Category, Customer, Nomenclature, Order, OrderLine

DATA_FILE = Path(__file__).parent.parent / "data/test_data.json"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


async def load_seed_data() -> None:
    data = load_json(DATA_FILE)

    async with async_session() as session:
        # 1. Категории: путь -> id для разрешения parent и category в номенклатуре
        path_to_category_id: dict[str, uuid.UUID] = {}

        for item in data["categories"]:
            name = item["name"]
            parent_path = item.get("parent")
            parent_id = path_to_category_id.get(parent_path) if parent_path else None
            cat = Category(name=name, parent_id=parent_id)
            session.add(cat)
            await session.flush()
            # Текущий путь категории
            if parent_path:
                current_path = f"{parent_path}/{name}"
            else:
                current_path = name
            path_to_category_id[current_path] = cat.id

        # 2. Номенклатура: имя -> id для заказов
        name_to_nomenclature: dict[str, Nomenclature] = {}

        for item in data["nomenclature"]:
            category_path = item["category"]
            cat_id = path_to_category_id[category_path]
            nom = Nomenclature(
                category_id=cat_id,
                name=item["name"],
                quantity=Decimal(str(item["quantity"])),
                price=Decimal(str(item["price"])),
            )
            session.add(nom)
            await session.flush()
            name_to_nomenclature[nom.name] = nom

        # 3. Клиенты: имя -> id
        name_to_customer: dict[str, Customer] = {}

        for item in data["customers"]:
            cust = Customer(
                name=item["name"],
                address=item.get("address"),
            )
            session.add(cust)
            await session.flush()
            name_to_customer[cust.name] = cust

        # 4. Заказы и позиции
        for order_data in data["orders"]:
            customer_name = order_data["customer"]
            created_at = datetime.datetime.strptime(
                order_data["created_at"], "%Y-%m-%d %H:%M:%S"
            ).replace(tzinfo=datetime.UTC)
            customer_id = name_to_customer[customer_name].id
            order = Order(
                customer_id=customer_id,
                created_at=created_at,
            )
            session.add(order)
            await session.flush()
            for line in order_data["lines"]:
                nom = name_to_nomenclature[line["nomenclature"]]
                order_line = OrderLine(
                    order_id=order.id,
                    nomenclature_id=nom.id,
                    quantity=int(line["quantity"]),
                    amount=Decimal(str(line["amount"])),
                )
                session.add(order_line)
                await session.flush()
        await session.commit()
        print("Тестовые данные успешно загружены.")


if __name__ == "__main__":
    asyncio.run(load_seed_data())
