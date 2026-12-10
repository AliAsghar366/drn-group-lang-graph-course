"""Regenerate the course datasets (deterministic). Run from langgraph_masterclass/: python common/data/make_data.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from common import decay as d

HERE = pathlib.Path(__file__).parent
BACKGROUND_CPS = 3.0          # measured separately: 10 minutes with the source removed

def main() -> None:
    t, c = d.simulate_counts(153.1, background_cps=BACKGROUND_CPS, n_points=60, seed=2)   # Ba-137m, 10 s bins
    d.write_csv(HERE / "ba137m_run1.csv", t, c)
    glitch = list(c); glitch[7] += 400                                                    # a burst of electrical noise
    d.write_csv(HERE / "ba137m_glitch.csv", t, glitch)
    print("wrote", sorted(p.name for p in HERE.glob("*.csv")))

if __name__ == "__main__":
    main()
