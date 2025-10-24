import hashlib
from datetime import datetime


class Block:
    def __init__(self, index: int, timestamp: str, data: str, previous_hash: str):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        payload = f"{self.index}|{self.timestamp}|{self.data}|{self.previous_hash}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = []
        self._create_genesis_block()

    def _create_genesis_block(self):
        if self.chain:
            return
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        genesis = Block(index=0, timestamp=ts, data="Genesis Block", previous_hash="0")
        self.chain.append(genesis)

    def add_block(self, data: str):
        if not self.chain:
            self._create_genesis_block()

        index = len(self.chain)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        prev_hash = self.chain[-1].hash
        new_block = Block(index=index, timestamp=ts, data=data, previous_hash=prev_hash)
        self.chain.append(new_block)

    def is_valid(self):
        if not self.chain:
            return False
        g = self.chain[0]
        if not (g.index == 0 and g.previous_hash == "0" and g.hash == g.calculate_hash()):
            return False
        for i in range(1, len(self.chain)):
            prev = self.chain[i - 1]
            cur = self.chain[i]
            if cur.index != prev.index + 1:
                return False
            if cur.previous_hash != prev.hash:
                return False
            if cur.hash != cur.calculate_hash():
                return False
        return True


if __name__ == "__main__":

    bc = Blockchain()
    bc.add_block("Документ A передан от Машаровой к Петрову")
    bc.add_block("Документ B подписан Петровым")
    bc.add_block("Документ C утвержден")

    for b in bc.chain:
        print(f"Блок #{b.index}")
        print(f"   Время:          {b.timestamp}")
        print(f"   Данные:         {b.data}")
        print(f"   Предыдущий хэш: {b.previous_hash}")
        print(f"   Хэш сохранённый: {b.hash}")
        print(f"   Хэш ожидаемый:   {b.calculate_hash()}")
    print("Целостность до изменений:", bc.is_valid())

    bc.chain[1].data = "Подмененная запись"

    for b in bc.chain:
        print(f"Блок #{b.index}")
        print(f"   Время:          {b.timestamp}")
        print(f"   Данные:         {b.data}")
        print(f"   Предыдущий хэш: {b.previous_hash}")
        print(f"   Хэш сохранённый: {b.hash}")
        print(f"   Хэш ожидаемый:   {b.calculate_hash()}")
    print("Целостность после подмены:", bc.is_valid())
