import hashlib
import json
from datetime import datetime


class Block:
    def __init__(self, index, data, previous_hash, timestamp=None):
        self.index = index
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """Вычисляет хэш текущего блока"""
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True)

        return hashlib.sha256(block_string.encode()).hexdigest()

    def __str__(self):
        return (f"Block #{self.index}\n"
                f"Timestamp: {self.timestamp}\n"
                f"Data: {self.data}\n"
                f"Previous Hash: {self.previous_hash}\n"
                f"Hash: {self.hash}")


class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis_block = Block(
            index=0,
            data="Genesis Block",
            previous_hash="0"
        )
        self.chain.append(genesis_block)

    def add_block(self, data):

        new_index = len(self.chain)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        previous_hash = self.chain[-1].hash
        new_block = Block(
            index=new_index,
            data=data,
            previous_hash=previous_hash,
            timestamp=timestamp
        )
        self.chain.append(new_block)

    def is_valid(self):

        genesis_block = self.chain[0]
        if genesis_block.index != 0:
            print(f"Ошибка: Генезис-блок имеет неверный index: {genesis_block.index} (должен быть 0)")
            return False

        if genesis_block.previous_hash != "0":
            print(f"Ошибка: Генезис-блок имеет неверный previous_hash: {genesis_block.previous_hash} (должен быть '0')")
            return False

        calculated_genesis_hash = genesis_block.calculate_hash()

        if genesis_block.hash != calculated_genesis_hash:
            print(f"Ошибка: Неверный хэш в блоке {genesis_block.index}")
            print(f"Ожидаемый хэш: {genesis_block.hash}")
            print(f"Фактический хэш: {calculated_genesis_hash}")
            return False

        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            if current_block.index != previous_block.index + 1:
                print(
                    f"Ошибка: Неправильный порядок индексов. Блок {current_block.index} следует за блоком {previous_block.index}")
                return False

            if current_block.previous_hash != previous_block.hash:
                print(f"Ошибка: Блок {current_block.index} имеет неверную ссылку на предыдущий блок")
                print(f"Ожидаемый previous_hash: {previous_block.hash}")
                print(f"Фактический previous_hash: {current_block.previous_hash}")
                return False

            calculated_hash = current_block.calculate_hash()
            if current_block.hash != calculated_hash:
                print(f"Ошибка: Неверный хэш в блоке {current_block.index}")
                print(f"Ожидаемый хэш: {calculated_hash}")
                print(f"Фактический хэш: {current_block.hash}")
                return False

        print("Проверка целостности: Все проверки пройдены успешно!")
        return True

    def display_chain(self):
        print("=" * 60)
        print("БЛОКЧЕЙН:")
        print("=" * 60)
        for block in self.chain:
            print(block)
            print("-" * 40)


if __name__ == "__main__":
    print("Создаем валидный блокчейн...")
    blockchain = Blockchain()

    transactions = [
        "Документ A передан от Иванова к Петрову",
        "Документ B передан от Петрова к Сидорову",
        "Документ C передан от Сидорова к Иванову"
    ]

    for transaction in transactions:
        blockchain.add_block(transaction)

    blockchain.display_chain()

    print("\nПроверяем валидный блокчейн:")
    is_valid = blockchain.is_valid()
    print(f"Блокчейн валиден: {is_valid}")
    print()
    print("Создаем невалидный блокчейн (изменяем данные)...")
    blockchain_corrupted = Blockchain()

    for transaction in transactions:
        blockchain_corrupted.add_block(transaction)

    blockchain_corrupted.chain[2].data = "Измененные данные! Хэш сломан!"

    print("Проверяем невалидный блокчейн:")
    is_valid_corrupted = blockchain_corrupted.is_valid()
    print(f"Блокчейн валиден: {is_valid_corrupted}")
    print()

    print("Создаем невалидный блокчейн (ломаем ссылки)...")
    blockchain_broken_links = Blockchain()

    for transaction in transactions:
        blockchain_broken_links.add_block(transaction)

    blockchain_broken_links.chain[1].previous_hash = "broken_hash_123"

    print("Проверяем блокчейн с broken links:")
    is_valid_broken = blockchain_broken_links.is_valid()
    print(f"Блокчейн валиден: {is_valid_broken}")
