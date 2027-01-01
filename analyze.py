import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("factory_log.csv")
print(df)

jams = df[df["event_type"] == "jam_fix"]
station_costs = jams.groupby("station")["cost"].sum()
print(station_costs)

station_costs.plot(kind="bar", color=["#FFB7B2", "#B5EAD7", "#C7CEEA"])
plt.title("Total Repair Cost by Station")
plt.xlabel("Station")
plt.ylabel("Cost ($)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("station_costs.png")
plt.show()
