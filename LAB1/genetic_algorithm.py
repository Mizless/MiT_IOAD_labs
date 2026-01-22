import numpy as np
import matplotlib.pyplot as plt



# Определение целевой функции
def fitness_function(x):

    return x * np.sin(10 * np.pi * x) + 2



# Создание класса ГА

class GeneticAlgorithm:
    def __init__(self, fitness_func, bounds, pop_size=50, n_generations=100,
                 crossover_rate=0.8, mutation_rate=0.1):
        self.fitness_func = fitness_func
        self.bounds = bounds
        self.pop_size = pop_size
        self.n_generations = n_generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.history = {'best_fitness': [], 'avg_fitness': []}

    def _initialize_population(self, distribution='uniform'):
        """
          'uniform': Равномерное распределение по всему диапазону.
          'normal': Нормальное распределение вокруг центра диапазона.
        """
        low, high = self.bounds
        if distribution == 'uniform':
            print("Инициализация: Равномерное распределение.")
            self.population = np.random.uniform(low, high, self.pop_size)
        elif distribution == 'normal':
            print("Инициализация: Нормальное распределение.")
            mean = (high + low) / 2
            std_dev = (high - low) / 4
            self.population = np.random.normal(mean, std_dev, self.pop_size)
            # Убедимся, что все значения находятся в пределах границ
            self.population = np.clip(self.population, low, high)
        else:
            raise ValueError("Неизвестный тип распределения")

    def _calculate_fitness(self):
        """Расчет приспособленности для каждого индивида в популяции."""
        return self.fitness_func(self.population)

    def _selection(self, fitness):
        """
        Отбор родителей (метод турнира).
        """
        parents = np.zeros(self.pop_size, dtype=self.population.dtype)
        for i in range(self.pop_size):
            # Выбираем двух случайных конкурентов
            competitor1_idx = np.random.randint(0, self.pop_size)
            competitor2_idx = np.random.randint(0, self.pop_size)
            # Побеждает тот, у кого 'fitness' выше
            if fitness[competitor1_idx] > fitness[competitor2_idx]:
                parents[i] = self.population[competitor1_idx]
            else:
                parents[i] = self.population[competitor2_idx]
        return parents

    def _crossover(self, parents):
        children = np.zeros(self.pop_size, dtype=self.population.dtype)
        for i in range(0, self.pop_size, 2):
            parent1, parent2 = parents[i], parents[i+1]
            if np.random.rand() < self.crossover_rate:
                # Простое усреднение для числовых значений
                child1 = (parent1 + parent2) / 2
                # Можно добавить и другие типы, например, случайную точку
                child2 = np.random.uniform(min(parent1, parent2), max(parent1, parent2))
                children[i], children[i+1] = child1, child2
            else:
                children[i], children[i+1] = parent1, parent2
        return children

    def _mutation(self, children):
        for i in range(self.pop_size):
            if np.random.rand() < self.mutation_rate:
                # Добавляем небольшое случайное значение из нормального распределения
                random_change = np.random.normal(0, (self.bounds[1] - self.bounds[0]) * 0.1)
                children[i] += random_change
        # Обрезаем значения, чтобы они не выходили за границы
        children = np.clip(children, self.bounds[0], self.bounds[1])
        return children

    def _print_stats(self, generation, fitness):
        """Вывод статистики по текущему поколению."""
        best_fitness = np.max(fitness)
        avg_fitness = np.mean(fitness)
        min_fitness = np.min(fitness)
        best_solution = self.population[np.argmax(fitness)]

        self.history['best_fitness'].append(best_fitness)
        self.history['avg_fitness'].append(avg_fitness)

        print(f"Поколение: {generation:3} | Лучшее значение: {best_fitness:6.3f} | "
              f"Среднее: {avg_fitness:6.3f} | Худшее: {min_fitness:6.3f} | "
              f"Лучшее решение (x): {best_solution:6.3f}")

    def run(self, initial_distribution='uniform'):
        self._initialize_population(distribution=initial_distribution)

        for gen in range(self.n_generations):
            fitness = self._calculate_fitness()
            self._print_stats(gen, fitness)
            parents = self._selection(fitness)
            children = self._crossover(parents)
            self.population = self._mutation(children)

        # Финальный результат
        final_fitness = self._calculate_fitness()
        best_idx = np.argmax(final_fitness)
        print("\n--- Исследование завершено ---")
        print(f"Лучшее найденное решение x = {self.population[best_idx]:.4f}")
        print(f"Максимальное значение функции f(x) = {final_fitness[best_idx]:.4f}")
        return self.history

# Параметры
BOUNDS = [-1, 2]
POP_SIZE = 50
N_GENERATIONS = 100
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.1

# Запуск с равномерным распределением
print("РАВНОМЕРНОЕ РАСПРЕДЕЛЕНИЕ")
ga_uniform = GeneticAlgorithm(fitness_function, BOUNDS, POP_SIZE, N_GENERATIONS, CROSSOVER_RATE, MUTATION_RATE)
history_uniform = ga_uniform.run(initial_distribution='uniform')

# Запуск с нормальным распределением
print("\nНОРМАЛЬНОЕ РАСПРЕДЕЛЕНИЕ")
ga_normal = GeneticAlgorithm(fitness_function, BOUNDS, POP_SIZE, N_GENERATIONS, CROSSOVER_RATE, MUTATION_RATE)
history_normal = ga_normal.run(initial_distribution='normal')


# Визуализация результатов
plt.figure(figsize=(12, 7))
plt.plot(history_uniform['best_fitness'], label='Лучший (равномерное)')
plt.plot(history_uniform['avg_fitness'], '--', label='Средний (равномерное)')
plt.plot(history_normal['best_fitness'], label='Лучший (нормальное)')
plt.plot(history_normal['avg_fitness'], '--', label='Средний (нормальное)')

plt.title('Сравнение сходимости ГА при разных начальных распределениях')
plt.xlabel('Поколение')
plt.ylabel('Значение целевой функции')
plt.axhline(y=3.85, color='r', linestyle=':', label='Глобальный максимум (~3.85)')
plt.legend()
plt.grid(True)

plt.savefig('results/crossover_rate(low).png')

plt.show()