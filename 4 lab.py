import hashlib
import json
import time
from datetime import datetime


class Block:
    def __init__(self, index, data, previous_hash, timestamp=None, creator="unknown", nonce=0, block_hash=None):
        self.index = index
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data = data
        self.previous_hash = previous_hash
        self.creator = creator
        self.nonce = nonce
        self.hash = block_hash or self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "creator": self.creator,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty):
        """Подбираем nonce, пока хеш не начинается с difficulty нулей."""
        target = "0" * difficulty
        # пересчитываем первый раз (на случай, если nonce был не 0)
        self.nonce = 0
        self.hash = self.calculate_hash()
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

    def __str__(self):
        return (f"Block #{self.index}\n"
                f"Timestamp: {self.timestamp}\n"
                f"Data: {self.data}\n"
                f"Creator: {self.creator}\n"
                f"Nonce: {self.nonce}\n"
                f"Previous Hash: {self.previous_hash}\n"
                f"Hash: {self.hash}")


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        self.create_genesis_block()

    def create_genesis_block(self):
        # Генезис майнить не обязательно
        genesis_block = Block(
            index=0,
            data="Genesis Block",
            previous_hash="0",
            creator="system",
            nonce=0
        )
        self.chain.append(genesis_block)

    # >>> СТРОГО ПО МЕТОДИЧКЕ <<<
    # 1) создаём блок с nonce=0 и временным хэшем
    # 2) вызываем mine_block(difficulty)
    # 3) добавляем в цепочку только после успешного майнинга
    def add_block(self, data, creator="unknown"):
        new_index = len(self.chain)
        previous_hash = self.chain[-1].hash
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        block = Block(
            index=new_index,
            data=data,
            previous_hash=previous_hash,
            timestamp=timestamp,
            creator=creator,
            nonce=0
        )

        print(f"Майнинг блока #{block.index} (difficulty={self.difficulty})...")
        t0 = time.time()
        block.mine_block(self.difficulty)
        t1 = time.time()
        print(f"Блок #{block.index} намайнен за {t1 - t0:.2f} сек: hash={block.hash}, nonce={block.nonce}")

        # финальная валидация и добавление
        if self.is_block_valid(block):
            self.chain.append(block)
            return block
        else:
            raise ValueError("Ошибка: блок не прошёл валидацию после майнинга!")

    def is_block_valid(self, block):
        # Хэш соответствует содержимому
        if block.calculate_hash() != block.hash:
            return False

        # Генезис
        if block.index == 0:
            return block.previous_hash == "0"

        # Индекс должен быть следующим
        if block.index != len(self.chain):
            return False

        # Связь с предыдущим
        prev = self.chain[block.index - 1]
        if block.previous_hash != prev.hash:
            return False

        # Соответствие сложности
        if not block.hash.startswith("0" * self.difficulty):
            return False

        return True

    # Вспомогательные методы (оставим для диагностики)
    def has_block_at_index(self, index):
        return index < len(self.chain)

    def is_valid(self):
        if not self.chain:
            print("Цепочка пуста")
            return False

        # Проверка генезиса
        g = self.chain[0]
        if g.index != 0 or g.previous_hash != "0":
            print("Ошибка: некорректный генезис")
            return False
        if g.hash != g.calculate_hash():
            print("Ошибка: неверный хэш генезиса")
            return False

        # Проверка остальной цепочки
        for i in range(1, len(self.chain)):
            cur = self.chain[i]
            prev = self.chain[i - 1]

            if cur.index != prev.index + 1:
                print(f"Ошибка индекса на {i}: {cur.index} vs {prev.index}")
                return False
            if cur.previous_hash != prev.hash:
                print(f"Ошибка связи на {i}: previous_hash != prev.hash")
                return False
            if cur.hash != cur.calculate_hash():
                print(f"Ошибка хэша на {i}: несоответствие данным")
                return False
            if not cur.hash.startswith("0" * self.difficulty):
                print(f"Ошибка сложности на {i}: {cur.hash} не начинается с {'0' * self.difficulty}")
                return False

        print("Все проверки пройдены успешно")
        return True


class Node:
    def __init__(self, node_id, difficulty=4):
        self.node_id = node_id
        self.blockchain = Blockchain(difficulty=difficulty)
        self.peers = []
        self.incoming_queue = []

    def add_peer(self, peer_node):
        if peer_node not in self.peers:
            self.peers.append(peer_node)

    def broadcast_block(self, block):
        print(f"{self.node_id}: рассылаю блок #{block.index} (hash: {block.hash[:16]}...)")
        for peer in self.peers:
            simulate_network_delivery(self, peer, block)

    # строго по методичке: узел сначала майнит/добавляет локально, потом рассылает
    def create_and_broadcast_block(self, data):
        block = self.blockchain.add_block(data=data, creator=self.node_id)
        self.broadcast_block(block)
        return block

    def receive_block(self, block):
        print(
            f"{self.node_id} получил блок #{block.index} от {block.creator} (hash: {block.hash[:16]}..., nonce={block.nonce})")

        # принимаем только «следующий» блок
        if block.index != len(self.blockchain.chain):
            print(f"{self.node_id}: отклонён — ожидался индекс {len(self.blockchain.chain)}, пришёл {block.index}")
            return False

        # локальная проверка валидности и сложности
        if self.blockchain.is_block_valid(block):
            self.blockchain.chain.append(block)
            print(f"{self.node_id}: принял блок #{block.index}!")
            # по желанию можно ретранслировать дальше
            self.broadcast_block(block)
            return True
        else:
            print(f"{self.node_id}: отклонён — блок невалиден (хеш/связь/сложность)")
            return False

    def process_next_message(self):
        if not self.incoming_queue:
            print(f"{self.node_id}: очередь сообщений пуста")
            return
        sender, block = self.incoming_queue.pop(0)
        print(f"{self.node_id} обрабатывает сообщение от {sender.node_id} (блок #{block.index})")
        self.receive_block(block)


def simulate_network_delivery(sender, receiver, block):
    print(f"СЕТЬ: доставка блока #{block.index} от {sender.node_id} к {receiver.node_id}")
    receiver.incoming_queue.append((sender, block))


if __name__ == "__main__":
    DIFF = 4

    node1 = Node("Node_1", difficulty=DIFF)
    node2 = Node("Node_2", difficulty=DIFF)
    node3 = Node("Node_3", difficulty=DIFF)

    # Соединяем узлы
    node1.add_peer(node2)
    node1.add_peer(node3)
    node2.add_peer(node1)
    node2.add_peer(node3)
    node3.add_peer(node1)
    node3.add_peer(node2)

    print(" Попытка конкурирующих блоков с индексом 1")
    # Узел 1 и узел 2 майнят свои версии блока #1
    node1.create_and_broadcast_block("Транзакция A")
    node2.create_and_broadcast_block("Транзакция B")

    # Обработка очередей (порядок доставки можно менять)
    print("Node3 обрабатывает входящие:")
    node3.process_next_message()
    node3.process_next_message()

    print("Node1 обрабатывает входящие:")
    node1.process_next_message()
    node1.process_next_message()

    print("Node2 обрабатывает входящие:")
    node2.process_next_message()
    node2.process_next_message()

    print(" Состояние блоков #1")
    print(f"Node1 блок №1: {node1.blockchain.chain[1].data}")
    print(f"Node2 блок №1: {node2.blockchain.chain[1].data}")
    print(f"Node3 блок №1: {node3.blockchain.chain[1].data}")

    # Проверка целостности
    print("Проверка цепочек")
    node1.blockchain.is_valid()
    node2.blockchain.is_valid()
    node3.blockchain.is_valid()
    print("ТЕСТ ЗАЩИТЫ ОТ ПОДДЕЛКИ")

    # 1. Изменяем данные в блоке
    original_data = node1.blockchain.chain[1].data
    node1.blockchain.chain[1].data = "ПОДДЕЛАННЫЕ ДАННЫЕ"
    print(f"1. Изменили данные: '{original_data}' → '{node1.blockchain.chain[1].data}'")

    # 2. Пытаемся пересчитать хеш без майнинга
    old_hash = node1.blockchain.chain[1].hash
    node1.blockchain.chain[1].hash = node1.blockchain.chain[1].calculate_hash()
    print(f"2. Хеш без майнинга: {node1.blockchain.chain[1].hash[:16]}...")

    # 3. Проверяем валидность
    print(f"3. Цепочка валидна: {node1.blockchain.is_valid()}")

    # 4. Перемайнинг блока
    print("4. Начинаем перемайнинг")
    t_start = time.time()
    node1.blockchain.chain[1].mine_block(DIFF)
    t_end = time.time()
    print(f"   Перемайнинг занял: {t_end - t_start:.2f} сек")
    print(f"   Цепочка валидна после перемайнинга: {node1.blockchain.is_valid()}")
