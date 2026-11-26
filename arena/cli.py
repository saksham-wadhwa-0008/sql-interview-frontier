"""Interactive Terminal CLI for SQL Interview Frontier."""
import sys
import argparse
from typing import Optional
from arena.problems.registry import get_all_problems, get_problem_by_id, get_problems_by_track
from arena.runner import grade_problem, execute_query
from arena.db import get_connection
from arena.config import DEFAULT_DB_PATH

# ANSI Color codes
BOLD = "\033[1m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
RESET = "\033[0m"

def print_banner():
    print(f"\n{BOLD}{CYAN}========================================================================{RESET}")
    print(f"{BOLD}{MAGENTA}   SQL INTERVIEW FRONTIER — AGGRESSIVE PRACTICE ARENA{RESET}")
    print(f"{BOLD}{CYAN}   BigQuery, T-SQL & ANSI SQL Practice Engine | 6 Industry Tracks{RESET}")
    print(f"{BOLD}{CYAN}========================================================================{RESET}\n")

def cmd_list(args):
    problems = get_all_problems()
    if args.track:
        problems = [p for p in problems if args.track.lower() in p.track.lower()]
    
    current_track = None
    for p in problems:
        if p.track != current_track:
            current_track = p.track
            print(f"\n{BOLD}{YELLOW}--- {current_track} ---{RESET}")
        
        diff_color = GREEN if p.difficulty == "Easy" else YELLOW if p.difficulty == "Medium" else RED
        print(f"  {BOLD}[{p.id}]{RESET} {p.title:<60} {diff_color}[{p.difficulty}]{RESET} ({p.category})")
    print(f"\nTotal Problems: {len(problems)}\n")

def cmd_show(args):
    p = get_problem_by_id(args.problem_id)
    if not p:
        print(f"{RED}Error: Problem '{args.problem_id}' not found.{RESET}")
        return
    print(f"\n{BOLD}{CYAN}========================================================================{RESET}")
    print(f"{BOLD}Problem: [{p.id}] {p.title}{RESET}")
    print(f"Track: {p.track} | Difficulty: {p.difficulty} | Category: {p.category}")
    print(f"{BOLD}{CYAN}========================================================================{RESET}\n")
    print(f"{BOLD}Description:{RESET}\n{p.description}\n")
    print(f"{BOLD}Tables Available:{RESET} {', '.join(p.schema_tables)}")
    print(f"\n{BOLD}Starter Query Template:{RESET}\n{p.starter_sql}")

def cmd_schema(args):
    conn = get_connection(str(DEFAULT_DB_PATH))
    cursor = conn.cursor()
    table_name = args.table_name
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        allowed_tables = {row[0] for row in cursor.fetchall()}
        if table_name not in allowed_tables:
            print(f"{RED}Table '{table_name}' does not exist or is not allowed.{RESET}")
            return
        cursor.execute(f'PRAGMA table_info("{table_name}");')
        cols = cursor.fetchall()
        if not cols:
            print(f"{RED}Table '{table_name}' does not exist.{RESET}")
            return
        print(f"\n{BOLD}{CYAN}Schema for table: {table_name}{RESET}")
        for col in cols:
            print(f"  - {col[1]:<25} {col[2]:<10} {'NOT NULL' if col[3] else ''}")
        
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 5;")
        rows = cursor.fetchall()
        print(f"\n{BOLD}Sample Data (First {len(rows)} rows):{RESET}")
        header = [col[1] for col in cols]
        print("  |  ".join(header))
        print("-" * 60)
        for r in rows:
            print("  |  ".join(str(val) for val in r))
        print("")
    finally:
        conn.close()

def cmd_test(args):
    p = get_problem_by_id(args.problem_id)
    if not p:
        print(f"{RED}Error: Problem '{args.problem_id}' not found.{RESET}")
        return
    
    query = args.query
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            query = f.read()
    
    if not query:
        print(f"{RED}Please provide a query string or use --file <path.sql>{RESET}")
        return
    
    print(f"\n{BOLD}Executing query for problem [{p.id}]...{RESET}\n")
    result = grade_problem(p, query)
    
    if result["passed"]:
        cand = result["candidate"]
        print(f"{BOLD}{GREEN}>>> [PASS] All test assertions satisfied! ({cand['execution_time_ms']} ms){RESET}")
        print(f"Rows returned: {cand['row_count']}")
        print(f"\nOutput columns: {', '.join(cand['columns'])}")
        print("Sample output:")
        for r in cand["rows"][:5]:
            print("  " + str(r))
    else:
        print(f"{BOLD}{RED}>>> [FAIL] {result['error_type']}{RESET}")
        print(f"{RED}{result['message']}{RESET}")
        if result.get("diff"):
            print(f"\nDiff details: {result['diff']}")

def cmd_solution(args):
    p = get_problem_by_id(args.problem_id)
    if not p:
        print(f"{RED}Error: Problem '{args.problem_id}' not found.{RESET}")
        return
    print(f"\n{BOLD}{YELLOW}Reference Solution for [{p.id}]:{RESET}\n")
    print(p.reference_sql)
    if p.bigquery_notes:
        print(f"\n{BOLD}{CYAN}BigQuery Notes:{RESET}\n{p.bigquery_notes}")
    if p.tsql_notes:
        print(f"\n{BOLD}{CYAN}T-SQL Notes:{RESET}\n{p.tsql_notes}")
    if p.analytical_breakdown:
        print(f"\n{BOLD}{MAGENTA}Analytical Breakdown & Interview Defense:{RESET}\n{p.analytical_breakdown}")

def main():
    print_banner()
    parser = argparse.ArgumentParser(description="SQL Interview Frontier Arena")
    subparsers = parser.add_subparsers(dest="command")

    # list
    p_list = subparsers.add_parser("list", help="List all available problems")
    p_list.add_argument("--track", help="Filter by track name")

    # show
    p_show = subparsers.add_parser("show", help="Show problem details and starter code")
    p_show.add_argument("problem_id", help="Problem ID (e.g. SWIGGY-01)")

    # schema
    p_schema = subparsers.add_parser("schema", help="Inspect table schema and sample data")
    p_schema.add_argument("table_name", help="Table name to inspect")

    # test
    p_test = subparsers.add_parser("test", help="Test your SQL query against problem")
    p_test.add_argument("problem_id", help="Problem ID")
    p_test.add_argument("query", nargs="?", help="SQL query string")
    p_test.add_argument("--file", help="Path to SQL file")

    # solution
    p_sol = subparsers.add_parser("solution", help="Reveal reference solution and interview breakdown")
    p_sol.add_argument("problem_id", help="Problem ID")

    args = parser.parse_args()
    if args.command == "list":
        cmd_list(args)
    elif args.command == "show":
        cmd_show(args)
    elif args.command == "schema":
        cmd_schema(args)
    elif args.command == "test":
        cmd_test(args)
    elif args.command == "solution":
        cmd_solution(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
