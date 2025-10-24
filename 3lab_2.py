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

    def is_block_valid(self, block):
        if block.calculate_hash() != block.hash:
            return False
        if block.index > 0:
            if block.previous_hash != self.chain[block.index - 1].hash:
                return False

        return True

    def has_block_at_index(self, index):
        return index < len(self.chain)

    def add_block_without_validation(self, block):
        temp_index = len(self.chain)
        temp_block = Block(
            index=temp_index,
            data=f"Temp block {temp_index}",
            previous_hash=self.chain[-1].hash if self.chain else "0"
        )
        self.chain.append(temp_block)
        self.chain[block.index] = block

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

        print("Все проверки пройдены успешно")
        return True


class Node:
    def __init__(self, node_id):
        self.node_id = node_id
        self.blockchain = Blockchain()
        self.peers = []
        self.incoming_queue = []

    def add_peer(self, peer_node):
        if peer_node not in self.peers:
            self.peers.append(peer_node)

    def broadcast_block(self, block):
        print(f"Узел {self.node_id} рассылает блок #{block.index}")
        for peer in self.peers:
            print(f"Отправка блока #{block.index} узлу {peer.node_id}")
            simulate_network_delivery(self, peer, block)

    def receive_block(self, block):
        print(f"Узел {self.node_id} получил блок #{block.index} с данными: '{block.data}'")

        if block.index != len(self.blockchain.chain):
            print(f"Отклонён: неверный индекс. Ожидался {len(self.blockchain.chain)}, получен {block.index}")
            return False

        if self.blockchain.is_block_valid(block):
            if not self.blockchain.has_block_at_index(block.index):
                self.blockchain.add_block_without_validation(block)
                self.broadcast_block(block)  # ретрансляция
                print(f"{self.node_id} принял блок #{block.index}!")
                return True
            else:
                print(f"Отклонён: блок с индексом {block.index} уже существует")
                return False
        else:
            print("Отклонён: недействительный хэш")
            return False

    def process_next_message(self):
        if not self.incoming_queue:
            print(f"Узел {self.node_id}: очередь сообщений пуста")
            return

        sender, block = self.incoming_queue.pop(0)
        print(f"Узел {self.node_id} обрабатывает сообщение от {sender.node_id} (блок #{block.index})")

        self.receive_block(block)


def simulate_network_delivery(sender, receiver, block):
    print(f"СЕТЬ: Доставка блока #{block.index} от {sender.node_id} к {receiver.node_id}")
    receiver.incoming_queue.append((sender, block))


if __name__ == "__main__":

    node1 = Node("Node_1")
    node2 = Node("Node_2")
    node3 = Node("Node_3")

    node1.add_peer(node2)
    node1.add_peer(node3)
    node2.add_peer(node1)
    node2.add_peer(node3)
    node3.add_peer(node1)
    node3.add_peer(node2)
    print("Node1 создаёт блок с 'Транзакция A' ")
    block_a = Block(
        index=1,
        data="Транзакция A",
        previous_hash=node1.blockchain.chain[-1].hash
    )
    node1.broadcast_block(block_a)

    print("Node3 обрабатывает блок от Node1")
    node3.process_next_message()

    print("Node2 обрабатывает блок от Node1")
    node2.process_next_message()

    print("Node1 обрабатывает блок от Node2")
    node1.process_next_message()

    print("Node2 создаёт блок с 'Транзакция B'")
    block_b = Block(
        index=1,
        data="Транзакция B",
        previous_hash=node2.blockchain.chain[-1].hash
    )
    node2.broadcast_block(block_b)

    print("Node3 обрабатывает блок от Node2 (должен быть отклонен)")
    node3.process_next_message()
    node2.process_next_message()
    node1.process_next_message()

    print("Проверяем состояние цепочек")
    print(f"Node1 блок №1: {node1.blockchain.chain[1].data}")
    print(f"Node2 блок №1: {node2.blockchain.chain[1].data}")
    print(f"Node3 блок №1: {node3.blockchain.chain[1].data}")
