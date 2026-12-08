"""Day 1 · Lab 3 — Draw your graph.  Run: python 03_visualize.py"""
import pathlib, importlib.util

here = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("hello", here / "01_hello_graph.py")
hello = importlib.util.module_from_spec(spec); spec.loader.exec_module(hello)


def main() -> None:
    # --8<-- [start:viz]
    g = hello.graph.get_graph()
    print("nodes:", list(g.nodes))
    print("edges:", [(e.source, e.target) for e in g.edges])
    mermaid = g.draw_mermaid()          # plain text; paste into any Mermaid viewer
    # --8<-- [end:viz]
    out = here / "hello_graph.mmd"
    out.write_text(mermaid)
    print("mermaid lines:", len(mermaid.strip().splitlines()), "-> saved", out.name)


if __name__ == "__main__":
    main()
