import hashlib
from datetime import datetime


# ----------------------------
# Блок
# ----------------------------
class Block:
    def __init__(self, index, timestamp, data, previous_hash, creator):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.creator = creator
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        payload = f"{self.index}|{self.timestamp}|{self.data}|{self.previous_hash}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def __repr__(self):
        return f"Block(index={self.index}, data={self.data}, creator={self.creator})"


# ----------------------------
# Блокчейн
# ----------------------------
class Blockchain:
    def __init__(self):
        self.chain = []
        self._create_genesis_block()

    def _create_genesis_block(self):
        if self.chain:
            return
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        genesis = Block(index=0, timestamp=ts, data="Genesis Block", previous_hash="0", creator="system")
        self.chain.append(genesis)

    def is_block_valid(self, block: "Block"):
        # Проверяем индекс, ссылку и хэш
        if block.index != len(self.chain):
            return False
        if block.previous_hash != self.chain[-1].hash:
            return False
        if block.hash != block.calculate_hash():
            return False
        return True

    def add_block_without_validation(self, block: "Block"):
        # Добавляем блок напрямую (после проверки)
        self.chain.append(block)


# ----------------------------
# Узел сети (Node)
# ----------------------------
class Node:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.blockchain = Blockchain()
        self.peers = []  # соседи
        self.processed_blocks = set()  # уже обработанные хэши
        self.incoming_queue = []  # очередь входящих сообщений (блоков)

    def add_peer(self, peer_node):
        if peer_node is not self and peer_node not in self.peers:
            self.peers.append(peer_node)

    def create_block(self, data: str):
        # Создаёт новый блок
        index = len(self.blockchain.chain)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        prev_hash = self.blockchain.chain[-1].hash
        new_block = Block(index, ts, data, prev_hash, self.node_id)
        print(f"{self.node_id}: создал блок #{new_block.index} ({data})")
        return new_block

    def has_block_at_index(self, index: int):
        # Проверяем, есть ли блок с таким индексом
        return any(b.index == index for b in self.blockchain.chain)

    def broadcast_block(self, block: "Block"):
        # Рассылаем блок всем соседям
        if block.hash in self.processed_blocks:
            return
        self.processed_blocks.add(block.hash)
        print(f"{self.node_id}: 🔁 рассылает блок #{block.index} ({block.data})")
        for peer in self.peers:
            simulate_network_delivery(self, peer, block)

    def receive_block(self, block: "Block"):
        # Приём и проверка блока
        if block.index != len(self.blockchain.chain):
            print(f"{self.node_id}: ❌ Отклонен: неверный индекс (ожидал {len(self.blockchain.chain)})")
            return False
        if self.blockchain.is_block_valid(block):
            if not self.has_block_at_index(block.index):
                self.blockchain.add_block_without_validation(block)
                self.broadcast_block(block)
                print(f"{self.node_id}: ✅ принял блок #{block.index} от {block.creator}!")
                return True
        else:
            print(f"{self.node_id}: ❌ Отклонен: недействительный хэш")
            return False
        return False

    def process_next_message(self):
        """Извлекает и обрабатывает следующее сообщение из очереди"""
        if not self.incoming_queue:
            print(f"{self.node_id}: очередь пуста")
            return
        sender, block = self.incoming_queue.pop(0)
        print(f"{self.node_id}: обрабатывает сообщение от {sender.node_id} (блок #{block.index})")
        self.receive_block(block)


# ----------------------------
# Симуляция доставки (с очередью)
# ----------------------------
def simulate_network_delivery(sender: Node, receiver: Node, block: Block):
    """Добавляет блок в очередь получателя (имитация задержки в сети)"""
    print(f"📨 {sender.node_id} → {receiver.node_id}: добавлен в очередь блок #{block.index} ({block.data})")
    receiver.incoming_queue.append((sender, block))


# ----------------------------
# Основная симуляция
# ----------------------------
if __name__ == "__main__":
    node1 = Node("Node_1")
    node2 = Node("Node_2")
    node3 = Node("Node_3")

    # Соединяем их в сеть (вариант из методички)
    node1.add_peer(node2)
    node1.add_peer(node3)
    node2.add_peer(node1)
    node2.add_peer(node3)
    node3.add_peer(node1)
    node3.add_peer(node2)

    print("\nСостояние старта: у всех только генезис-блок")
    for n in (node1, node2, node3):
        print(f"{n.node_id}: len(chain)={len(n.blockchain.chain)}, last='{n.blockchain.chain[-1].data}'")

    # Node1 и Node2 создают блоки одновременно
    blockA = node1.create_block("Транзакция A")
    blockB = node2.create_block("Транзакция B")

    print("\n=== Шаг 1: Node1 рассылает блок A ===")
    node1.broadcast_block(blockA)

    print("\n=== Шаг 2: Node2 рассылает блок B ===")
    node2.broadcast_block(blockB)

    print("\n=== Шаг 3: Узлы обрабатывают входящие очереди ===")
    # порядок обработки имитирует сетевую задержку — кто получит первый блок
    node3.process_next_message()  # например, Node3 первым получает A
    node2.process_next_message()
    node1.process_next_message()

    node3.process_next_message()  # обработка блока B
    node2.process_next_message()
    node1.process_next_message()

    print("\n--- Итоговые данные ---")
    for n in (node1, node2, node3):
        print(f"{n.node_id}: последний блок -> {n.blockchain.chain[-1].data}")
