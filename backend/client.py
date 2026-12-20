"""Интерактивный консольный клиент для демонстрации API."""
import requests

def main():
    """Выполняет вход и предоставляет меню управления запусками."""
    base=input("URL API [http://localhost:8000]: ").strip() or "http://localhost:8000"
    username=input("Логин: "); password=input("Пароль: ")
    response=requests.post(base+"/auth/login",json={"username":username,"password":password})
    response.raise_for_status()
    headers={"Authorization":"Bearer "+response.json()["access_token"]}
    remembered=[]
    while True:
        print("\\n1 Типы задач  2 Запустить  3 Статусы  4 Результат  0 Выход")
        choice=input("> ").strip()
        if choice=="0": break
        if choice=="1":
            print(requests.get(base+"/tasks/types",headers=headers).json())
        elif choice=="2":
            kind=input("Тип (busy/primes): ")
            raw=input('Параметры JSON (например {"seconds":8}): ')
            r=requests.post(base+"/tasks",headers=headers,json={"task_type":kind,"params":__import__("json").loads(raw)})
            print(r.json())
            if r.ok: remembered.append(r.json()["run_id"])
        elif choice=="3":
            print(requests.get(base+"/tasks",headers=headers).json())
            print("Запомненные ID:",remembered)
        elif choice=="4":
            rid=input("ID запуска: ")
            print(requests.get(base+f"/tasks/{rid}",headers=headers).json())
        else: print("Неизвестная команда")

if __name__=="__main__":
    main()
