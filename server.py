from mcp.server.mcpserver import MCPServer
import os
import sys

mcp = MCPServer("PyAnsys-Runner")
SESSIONS = {"fluent": None}

@mcp.tool()
def check_ansys_packages() -> str:
    """Sprawdza zainstalowane wersje PyFluent, PyGeometry i PyAEDT."""
    import ansys.fluent.core as pyfluent
    import ansys.geometry.core as pygeometry
    import pyaedt
    return (
        f"PyFluent: {pyfluent.__version__}\n"
        f"PyGeometry: {pygeometry.__version__}\n"
        f"PyAEDT: {pyaedt.__version__}"
    )

@mcp.tool()
def start_fluent_session(working_dir: str, processors: int = 4, show_gui: bool = True) -> str:
    """Uruchamia sesję Ansys Fluent we wskazanym katalogu roboczym."""
    import ansys.fluent.core as pyfluent
    os.makedirs(working_dir, exist_ok=True)
    SESSIONS["fluent"] = pyfluent.launch_fluent(
        mode="solver",
        precision="double",
        processor_count=processors,
        ui_mode="gui" if show_gui else "no_gui",
        cwd=working_dir
    )
    return f"Sesja Ansys Fluent uruchomiona (rdzenie: {processors}, GUI: {show_gui}) w {working_dir}."

@mcp.tool()
def load_case_and_test_run(case_path: str, iterations: int = 5) -> str:
    """Wczytuje plik .cas.h5, wykonuje inicjalizację i zadaną liczbę iteracji testowych."""
    solver = SESSIONS.get("fluent")
    if solver is None:
        return "Błąd: Brak aktywnej sesji. Wywołaj najpierw start_fluent_session."
    if not os.path.exists(case_path):
        return f"Błąd: Nie znaleziono pliku {case_path}."

    solver.file.read_case(file_name=case_path)
    solver.solution.initialization.hybrid_initialize()
    solver.solution.run_calculation.iterate(iter_count=iterations)
    return f"Sukces: Wczytano {case_path} i wykonano {iterations} iteracji."
    
@mcp.tool()
def execute_pyfluent_code(python_code: str) -> str:
    """Wykonuje kod PyFluent na aktywnej sesji 'solver'."""
    if not (solver := SESSIONS.get("fluent")):
        return "Błąd: Brak aktywnej sesji Fluent."
    env = {"solver": solver, "os": os}
    try:
        exec(python_code, {}, env)
        return str(env.get("result", "OK"))
    except Exception as e:
        return f"Błąd: {e}"

@mcp.tool()
def close_fluent_session() -> str:
    """Zamyka aktywną sesję Ansys Fluent i zwalnia licencję."""
    solver = SESSIONS.get("fluent")
    if solver is not None:
        solver.exit()
        SESSIONS["fluent"] = None
        return "Sesja Fluent zamknięta, licencja zwolniona."
    return "Brak otwartej sesji."

if __name__ == "__main__":
    print("Serwer MCP PyAnsys uruchomiony i czeka na klienta...", file=sys.stderr)
    mcp.run()