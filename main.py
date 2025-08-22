import sys
from typing import Dict, List, Any


class InMemoryDatabase:
    def __init__(self):
        self.data: Dict[str, str] = {}
        self.transactions: List[Dict[str, Any]] = []

    def set(self, key: str, value: str) -> None:
        if self.transactions:
            current_transaction = self.transactions[-1]
            
            if key not in current_transaction['changes']:
                current_transaction['changes'][key] = {
                    'old_value': self.data.get(key),
                    'has_old_value': key in self.data
                }
        
        self.data[key] = value

    def get(self, key: str) -> str:
        return self.data.get(key, 'NULL')

    def unset(self, key: str) -> None:
        if self.transactions:
            current_transaction = self.transactions[-1]
            
            if key not in current_transaction['changes']:
                current_transaction['changes'][key] = {
                    'old_value': self.data.get(key),
                    'has_old_value': key in self.data
                }
        
        self.data.pop(key, None)

    def counts(self, value: str) -> int:
        return sum(1 for v in self.data.values() if v == value)

    def find(self, value: str) -> List[str]:
        return [k for k, v in self.data.items() if v == value]

    def begin(self) -> None:
        self.transactions.append({'changes': {}})

    def rollback(self) -> None:
        if not self.transactions:
            print('NO TRANSACTION')
            return

        transaction = self.transactions.pop()
        
        for key, change in transaction['changes'].items():
            if change['has_old_value']:
                self.data[key] = change['old_value']
            else:
                self.data.pop(key, None)

    def commit(self) -> None:
        if not self.transactions:
            print('NO TRANSACTION')
            return

        self.transactions.pop()


class DatabaseConsole:
    def __init__(self):
        self.db = InMemoryDatabase()

    def process_command(self, command_line: str) -> bool:
        """Обрабатывает команду. Возвращает False если нужно завершить приложение."""
        if not command_line.strip():
            return True

        parts = command_line.strip().split()
        if not parts:
            return True

        command = parts[0].upper()
        args = parts[1:]

        try:
            if command == 'SET':
                if len(args) != 2:
                    print('Usage: SET <key> <value>')
                    return True
                self.db.set(args[0], args[1])

            elif command == 'GET':
                if len(args) != 1:
                    print('Usage: GET <key>')
                    return True
                print(self.db.get(args[0]))

            elif command == 'UNSET':
                if len(args) != 1:
                    print('Usage: UNSET <key>')
                    return True
                self.db.unset(args[0])

            elif command == 'COUNTS':
                if len(args) != 1:
                    print('Usage: COUNTS <value>')
                    return True
                print(self.db.counts(args[0]))

            elif command == 'FIND':
                if len(args) != 1:
                    print('Usage: FIND <value>')
                    return True
                keys = self.db.find(args[0])
                if not keys:
                    print('NULL')
                else:
                    for key in keys:
                        print(key)

            elif command == 'BEGIN':
                self.db.begin()

            elif command == 'ROLLBACK':
                self.db.rollback()

            elif command == 'COMMIT':
                self.db.commit()

            elif command == 'END':
                print('Goodbye!')
                return False

            else:
                print(f'Unknown command: {command}')
                print('Available commands: SET, GET, UNSET, COUNTS, FIND, BEGIN, ROLLBACK, COMMIT, END')

        except Exception as e:
            print(f'Error: {e}')

        return True

    def run(self) -> None:
        """Главный цикл приложения."""
        print('In-Memory Database Console')
        print('Available commands: SET, GET, UNSET, COUNTS, FIND, BEGIN, ROLLBACK, COMMIT, END')
        print('Press Ctrl+D to exit, or type END')
        print()

        try:
            while True:
                try:
                    command_line = input('> ')
                    if not self.process_command(command_line):
                        break
                except EOFError:
                    print('\nGoodbye!')
                    break
                except KeyboardInterrupt:
                    print('\nGoodbye!')
                    break
        except Exception as e:
            print(f'Unexpected error: {e}')
            sys.exit(1)


def main():
    """Точка входа в приложение."""
    console = DatabaseConsole()
    console.run()


if __name__ == '__main__':
    main()