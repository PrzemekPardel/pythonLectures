"""Rozwiązania ćwiczeń z modułu 01."""
import math

# 1. BMI
mass, height = 72.4, 178
bmi = mass / (height / 100) ** 2
print(f"BMI = {bmi:.1f}")

# 2. Prędkość w km/h
time_s = 4.37
speed_kmh = 30 / time_s * 3.6
print(f"prędkość = {speed_kmh:.2f} km/h")

# 3. Warunek kwalifikacji
age, injured = 27, False
eligible = 18 <= age <= 35 and not injured
print(eligible)

# 4. 0.1 * 3 nie jest dokładnie równe 0.3, bo 0.1 nie ma skończonej
#    reprezentacji binarnej; wynik to 0.30000000000000004.
print(0.1 * 3 == 0.3, 0.1 * 3)
print(math.isclose(0.1 * 3, 0.3))

# 5. Raport testu chi-kwadrat
chi2, df, p = 7.8146, 2, 0.02012
p_txt = "p < .001" if p < 0.001 else "p = " + f"{p:.3f}".lstrip("0")
print(f"chi2({df}) = {chi2:.2f}, {p_txt}")
