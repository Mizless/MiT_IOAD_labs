1.	Формулировка проблемы
Современные LLM способны генерировать программный код, однако качество создаваемых ими решений остаётся непредсказуемым: сгенерированный код может быть корректным и эффективно решать поставленную задачу, но нередко содержит ошибки, неоптимальные конструкции, уязвимости или не соответствует лучшим практикам разработки. Отсутствие устойчивых критериев и общепринятых методик оценки качества автоматически генерируемого кода создаёт неопределённость при его использовании в реальных проектах и усложняет интеграцию LLM в профессиональные процессы разработки.
2.	Гипотеза
Собственно написанный программный код, окажется быстрее по времени исполнения и устойчивее к увеличению входных данных.
3.	План исследования
1.	Реализовать собственное решение исходной задачи
2.	Выбрать 4 LLM для генерации кода
3.	Сгенерировать 4 решения исходной задачи
4.	С помощью самих LLM исправить их реализации, в случае первичных ошибок
5.	Сравнить среднее время исполнения кода при 1000000 количестве повторений.
4.	План эксперимента
Для реализации собственного решения были уточнены детали, после чего сгенерировано с помощью LLM список входных данных. А также все данные были вручную проверены и отредактированы для того, чтобы входные данные содержали особые значения, из-за которых плохой алгоритм может выдавать не корректные значения.
Для тестирования и сравнения результатов были написаны функции, сравнивающие вывод в консоль, и указывающие в какой строчке были найдены различия.
5.	Реализация эксперимента
Было выбрано 4 LLM: ChatGPT, Grok, Qwen, DeepSeek. Для всех был задан одинаковый промт, чтобы достичь повторяемости результата:
Листинг 1. Промт для LLM
Дано 2 файла со списками студентов-участников 2 олимпиад. В каждом файле построчно расположены фамилии студентов. Если студент занял призовое место (1,2,3), то через пробел указывается номер места. Если призового места не занял - ничего не указывается. Распечатать общий список по следующей логике.

Если студент участвовал только в одной олимпиаде и ничего не занял -он допускается до экзамена
(напротив его фамилии выводится «д»), участвовал в двух олимпиадах и ничего не занял - получает 3 на экзамене (напротив его фамилии выводится «3»), участвовал в двух олимпиадах и в одной занял призовое место - получает 4 на экзамене (напротив его фамилии выводится «4»), участвовал в двух олимпиадах и в обеих занял призовые места - получает 5 на экзамене (напротив его фамилии выводится «5»)


Доп информация:
1. Если участвовал только в одной олимпиаде -"д", независимо от того занял
что-то или нет
2. В каждом файле до 300 фамилий

Пример файла:

olymp1.txt
Иванов 1
Петров 2
Сидоров 3
Кузнецов
Смирнов 1
Попов
Васильев 2
Новиков
Федоров

olymp2.txt
Сидоров 2
Кузнецов 1
Попов 3
Васильев
Новиков 1
Федоров 2
Волков
Лебедев 2
Козлов 3
Соколов
Егоров 1
Орлов
Андреев 2
Назаров
Зайцев
Павлов 3
Макаров


Язык Python, можно использовать любые библиотеки. Нужно реализовать в одной функции “название LLM”_realisation(). Сделай оптимизированно, без комментариев и с низким значением количества строк кода.
После чего быстрее всех дал результат ChatGPT. Но, результат содержал ошибки в реализации, из-за чего выдавал неверный результат. Главная ошибка была в том, что считалось, что фамилии в файле не повторяются. Из-за чего пришлось отправить ещё один промт с уточнением этого.
Далее дал результат DeepSeek, который также имел проблемы. После него Qwen. Данная LLM справилась сразу с задачей. И наконец Grok также выдал своё решение.
Листинг 2. Результат первых ответов
Сравнение вывода функций:
my_own_realisation vs grok_realisation: ОТЛИЧАЮТСЯ
my_own_realisation vs chatgpt_realisation: ОТЛИЧАЮТСЯ
my_own_realisation vs deepseek_realisation: ОТЛИЧАЮТСЯ
my_own_realisation vs qwen_realisation: СОВПАДАЮТ
grok_realisation vs chatgpt_realisation: СОВПАДАЮТ
grok_realisation vs deepseek_realisation: ОТЛИЧАЮТСЯ
grok_realisation vs qwen_realisation: ОТЛИЧАЮТСЯ
chatgpt_realisation vs deepseek_realisation: ОТЛИЧАЮТСЯ
chatgpt_realisation vs qwen_realisation: ОТЛИЧАЮТСЯ
deepseek_realisation vs qwen_realisation: ОТЛИЧАЮТСЯ


етальный анализ различий


Различия между my_own_realisation и grok_realisation:
- Строка 29:
  my_own_realisation: Владимиров 4
  grok_realisation: Владимиров 3

Различия между my_own_realisation и chatgpt_realisation:
- Строка 29:
  my_own_realisation: Владимиров 4
  chatgpt_realisation: Владимиров 3

Различия между my_own_realisation и deepseek_realisation:
- Строка 1:
  my_own_realisation: Абрамов 3
  deepseek_realisation: Абрамов д
- Строка 2:
  my_own_realisation: Агафонов 3
  deepseek_realisation: Агафонов д
- Строка 3:
  my_own_realisation: Александров 4
  deepseek_realisation: Александров д
- Строка 4:
  my_own_realisation: Алексеев 4
  deepseek_realisation: Алексеев д
- Строка 5:
  my_own_realisation: Алехин 3
  deepseek_realisation: Алехин д
- Строка 6:
  my_own_realisation: Андреев 4
  deepseek_realisation: Андреев д
- Строка 7:
  my_own_realisation: Анисимов 3
  deepseek_realisation: Анисимов д
- Строка 8:
  my_own_realisation: Антонов 3
  deepseek_realisation: Антонов д
- Строка 9:
  my_own_realisation: Артемьев 4
  deepseek_realisation: Артемьев д
- Строка 10:
  my_own_realisation: Архипов 3
  deepseek_realisation: Архипов д
.. .. .. 
- Строка 262:
  deepseek_realisation: Яковлев д
  qwen_realisation: Яковлев 3
- Строка 263:
  deepseek_realisation: Яшин д
  qwen_realisation: Яшин 3
ChatGPT, DeepSeek, Grok не справились с задачей сразу. И у них у всех была проблема в том, что языковые модели не учитывали, что в пределах одного файла фамилии могут повторяться. Но после ещё одного промта, модели исправили своё решение, и оно стало работать верно.
Листинг 3. Результат вторых ответов
Сравнение вывода функций:
my_own_realisation vs grok_realisation: СОВПАДАЮТ
my_own_realisation vs chatgpt_realisation: СОВПАДАЮТ
my_own_realisation vs deepseek_realisation: СОВПАДАЮТ
my_own_realisation vs qwen_realisation: СОВПАДАЮТ
grok_realisation vs chatgpt_realisation: СОВПАДАЮТ
grok_realisation vs deepseek_realisation: СОВПАДАЮТ
grok_realisation vs qwen_realisation: СОВПАДАЮТ
chatgpt_realisation vs deepseek_realisation: СОВПАДАЮТ
chatgpt_realisation vs qwen_realisation: СОВПАДАЮТ
deepseek_realisation vs qwen_realisation: СОВПАДАЮТ
Далее был написан алгоритм, который 1000000 раз запускает эти функции и вычисляет сколько времени они потратили на исполнение. Данное число повторений позволяет минимизировать влияние на время исполнение работы других программ, операционной системы, механизма работы процессора.
Листинг 4. Результат вычисления среднего времени выполнения
Среднее время выполнения (сек):
my_own_realisation     0.0007586445
grok_realisation       0.0008555030
chatgpt_realisation    0.0007979548
deepseek_realisation   0.0007719212
qwen_realisation       0.0007902487

Сортировка по скорости (от самой быстрой):
my_own_realisation     0.0007586445
deepseek_realisation   0.0007719212
qwen_realisation       0.0007902487
chatgpt_realisation    0.0007979548
grok_realisation       0.0008555030
Судя по результатам, самой быстрой оказалась реализация без LLM. Это следовало ожидать, поскольку, анализируя код, все модели выдавали решение с помощью использования конструкций if else в разных видах, что во многих случаях может негативно сказываться на производительности.
А также следует заметить, что Grok выдал результат с наименьшим количеством числа строк кода, но время выполнения его дольше всех.
Если анализировать асимптотическую сложность, то все одинаково справились с данной задачей, поскольку у всех реализаций сложность O (n + m * log m).
Листинг 5. Собственная реализация
def my_own_realisation():
    with open('olymp1.txt') as f1, open('olymp2.txt') as f2:
        lines = f1.readlines() + f2.readlines()

    surname_count = {}
    for line in lines:
        split_line = line.split()
        surname = split_line[0]

        if surname not in surname_count:
            surname_count[surname] = {'score': 1 if len(split_line) >= 2 else 0, 'count': 1}
            continue

        surname_count[surname]['score'] += 1 if len(split_line) >= 2 else 0
        surname_count[surname]['count'] += 1

    sorted_surnames = sorted(surname_count.items())
    for surname, data in sorted_surnames:
        postfix = 5 + data['score'] - 2 if data['count'] > 1 else 'д'
        print(f"{surname} {postfix}")
Листинг 6. Реализация Qwen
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
Листинг 7. Реализация DeepSeek
def deepseek_realisation():
    d1, d2 = {}, {}
    with open('olymp1.txt') as f1, open('olymp2.txt') as f2:
        for f, d in [(f1, d1), (f2, d2)]:
            for line in f:
                parts = line.split()
                name, prize = parts[0], len(parts) > 1
                d[name] = d.get(name, False) or prize

    all_names = set(d1) | set(d2)
    for name in sorted(all_names):
        p1, p2 = name in d1, name in d2
        pr1, pr2 = d1.get(name, False), d2.get(name, False)
        if p1 + p2 == 1:
            print(name, 'д')
        else:
            print(name, [3, 4, 5][pr1 + pr2])
Листинг 8. Реализация ChatGPT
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
Листинг 9. Реализация Grok
def grok_realisation():
    d1={};[d1.update({p[0]:d1.get(p[0],False)or len(p)>1}) for l in open('olymp1.txt') if (p:=l.strip().split())]
    d2={};[d2.update({p[0]:d2.get(p[0],False)or len(p)>1}) for l in open('olymp2.txt') if (p:=l.strip().split())]
    for s in sorted(set(d1)|set(d2)):print(s,'д'if s not in d1 or s not in d2 else'5'if d1[s]and d2[s]else'4'if d1[s]or d2[s]else'3')
6.	Вывод
В ходе исследования была проведена комплексная оценка способности современных LLM генерировать корректный, оптимизированный и надёжный программный код. Результаты эксперимента показали, что корректность кода без уточнений не гарантируется.
Только одна модель (Qwen) смогла корректно решить задачу с первого раза. Остальные LLM допустили похожие логические ошибки — в частности, игнорировали возможность повторения фамилий в одном файле. Это подтверждает, что даже современные модели склонны упрощать задачу и опираться на вероятностные паттерны, а не на строгое формальное выполнение условий. После дополнительного уточнения все модели сумели исправить свои решения, что показывает важность чёткого и детального промта.
LLM-реализации уступают вручную написанному коду по скорости. Это подтверждает, что человеческий код оказывается быстрее и устойчивее, поскольку программист осознанно выбирает структуры данных и минимизирует количество лишних операций, тогда как LLM генерируют код, основанный на шаблонах и «безопасных» универсальных конструкциях (часто с избытком условий и проверок).
Эксперимент наглядно показывает, что LLM могут быть хорошим инструментом для генерации черновых решений, поиска идей или облегчения рутины, но без строгой спецификации они ошибаются, без проверки их нельзя использовать в ответственных задачах, их код редко бывает оптимальным без ручной доработки.
