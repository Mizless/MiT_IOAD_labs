from itertools import count
import io
import sys
import time

def my_own_realisation():
    d1 = {}
    with open('olymp1.txt', encoding='utf-8') as f:
        for line in f:
            parts = line.split()
            if not parts: continue
            name = parts[0]
            prize = len(parts) > 1
            if prize:
                d1[name] = True
            elif name not in d1:
                d1[name] = False

    d2 = {}
    with open('olymp2.txt', encoding='utf-8') as f:
        for line in f:
            parts = line.split()
            if not parts: continue
            name = parts[0]
            prize = len(parts) > 1
            if prize:
                d2[name] = True
            elif name not in d2:
                d2[name] = False

    for name in sorted(d1.keys() | d2.keys()):
        p1 = d1.get(name)
        p2 = d2.get(name)
        
        if p1 is not None and p2 is not None:
            print(f"{name} {3 + p1 + p2}")
        else:
            print(f"{name} д")

def grok_realisation():
    d1={};[d1.update({p[0]:d1.get(p[0],False)or len(p)>1}) for l in open('olymp1.txt', encoding='utf-8') if (p:=l.split())]
    d2={};[d2.update({p[0]:d2.get(p[0],False)or len(p)>1}) for l in open('olymp2.txt', encoding='utf-8') if (p:=l.split())]
    for s in sorted(set(d1)|set(d2)):
        print(s, 'д' if s not in d1 or s not in d2 else 3 + int(d1[s]) + int(d2[s]))

def chatgpt_realisation():
    def read(p):
        d={}
        for l in open(p, encoding='utf-8'):
            s=l.split()
            if not s: continue
            n=s[0]
            win = len(s)>1 and s[1] in '123'
            d[n] = d.get(n, False) or win
        return d

    a, b = read('olymp1.txt'), read('olymp2.txt')
    for n in sorted(set(a) | set(b)):
        if (n in a) ^ (n in b):
            print(n, 'д')
        else:
            print(n, '345'[(a.get(n, False) + b.get(n, False))])

def deepseek_realisation():
    def get_data(filename):
        data = {}
        with open(filename, encoding='utf-8') as f:
            lines = f.readlines()
            valid_lines = sorted([l for l in lines if l.strip()])
            for line in valid_lines:
                parts = line.split()
                if not parts: continue
                name = parts[0]
                has_prize = len(parts) > 1
                data[name] = data.get(name, False) or has_prize
        return data

    d1 = get_data('olymp1.txt')
    d2 = get_data('olymp2.txt')
    
    all_names = sorted(set(d1) | set(d2))
    for name in all_names:
        in_1 = name in d1
        in_2 = name in d2
        if in_1 and in_2:
            prizes = (1 if d1[name] else 0) + (1 if d2[name] else 0)
            if prizes == 2:
                print(f"{name} 5")
            elif prizes == 1:
                print(f"{name} 4")
            else:
                print(f"{name} 3")
        else:
            print(f"{name} д")

def qwen_realisation():
    students = {}
    for fname in ['olymp1.txt', 'olymp2.txt']:
        with open(fname, encoding='utf-8') as f:
            for line in f:
                if not (line := line.strip()): continue
                parts = line.split()
                surname = parts[0]
                prize = len(parts) > 1 and parts[1] in {'1', '2', '3'}
                entry = students.setdefault(surname, [0, 0])
                entry[0] += 1
                entry[1] += prize
    for surname in sorted(students):
        part, prizes = students[surname]
        res = 'д' if part == 1 else '5' if prizes == 2 else '4' if prizes == 1 else '3'
        print(surname, res)

def capture_output(func):
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
        func()
        return sys.stdout.getvalue().strip().split("\n")
    finally:
        sys.stdout = old_stdout

def compare_all(runs=100):
    funcs = [
        ("my_own", my_own_realisation),
        ("grok", grok_realisation),
        ("chatgpt", chatgpt_realisation),
        ("deepseek", deepseek_realisation),
        ("qwen", qwen_realisation),
    ]

    results = {}
    avg_timings = {}

    print(f"=== ЗАПУСК ТЕСТИРОВАНИЯ ({runs} прогонов) ===")
    
    for i, (name, f) in enumerate(funcs, 1):
        print(f"[{i}/{len(funcs)}] Тестирование {name}...", end='', flush=True)
        
        results[name] = capture_output(f)
        
        start = time.perf_counter()
        for _ in range(runs):
            capture_output(f)
        end = time.perf_counter()
        
        avg_timings[name] = (end - start) / runs
        print(f" OK ({avg_timings[name]:.6f} сек)")

    print("\n=== РЕЗУЛЬТАТЫ СРАВНЕНИЯ ===")
    
    reference_name = "my_own"
    reference_res = results[reference_name]
    
    all_match = True
    for name in results:
        if name == reference_name: continue
        if results[name] != reference_res:
            print(f"[!] {name} ОТЛИЧАЕТСЯ от эталона!")
            all_match = False
            diff_count = 0
            r1, r2 = reference_res, results[name]
            for k in range(max(len(r1), len(r2))):
                l1 = r1[k] if k < len(r1) else "<missing>"
                l2 = r2[k] if k < len(r2) else "<missing>"
                if l1 != l2:
                    print(f"    Строка {k+1}: {reference_name}={l1} | {name}={l2}")
                    diff_count += 1
                    if diff_count >= 3:
                        print("    ...")
                        break
        else:
            print(f"[+] {name}: корректно")

    print("\n=== РЕЙТИНГ ПРОИЗВОДИТЕЛЬНОСТИ ===")
    sorted_timings = sorted(avg_timings.items(), key=lambda x: x[1])
    fastest_time = sorted_timings[0][1]
    
    print(f"{'Место':<6} | {'Функция':<20} | {'Время (сек)':<12} | {'Разница'}")
    print("-" * 55)
    
    for i, (name, t) in enumerate(sorted_timings, 1):
        diff = t - fastest_time
        diff_str = "-" if i == 1 else f"+{diff:.6f}"
        print(f"{i:<6} | {name:<20} | {t:.6f}     | {diff_str}")

def main():
    compare_all()

if __name__ == "__main__":
    main()