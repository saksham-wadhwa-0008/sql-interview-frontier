#!/usr/bin/env bash
# ====================================================================
# SQL Interview Frontier — Quick Launch Script
# ====================================================================

set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

export PYTHONPATH="$DIR:$PYTHONPATH"

# Ensure DB is seeded
if [ ! -f "arena/data/frontier_arena.db" ]; then
    echo "Initializing and seeding database..."
    python3 -m arena.seed.generator
fi

CMD="${1:-web}"

if [ "$CMD" = "web" ]; then
    PORT="${2:-8080}"
    echo "Launching SQL Interview Frontier Web Arena at http://localhost:$PORT..."
    python3 -m arena.server "$PORT"
elif [ "$CMD" = "cli" ]; then
    shift
    python3 -m arena.cli "$@"
elif [ "$CMD" = "test" ]; then
    echo "Running unit test suites..."
    python3 -m unittest discover tests
elif [ "$CMD" = "reseed" ]; then
    echo "Rebuilding and reseeding database..."
    python3 -m arena.seed.generator
else
    echo "Usage: ./run_arena.sh [web [port] | cli [args] | test | reseed]"
    exit 1
fi
