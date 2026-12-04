"""Adapters for the Local Codebase Workbench.

Every adapter calls a core use case or implements a core-owned port, and adapters never import
each other (AD-1). This package exists in the documentation repository as a transfer staging
area: the canonical home is ``~/a9-bmad-workbench-v1/adapters/`` on the A9, where the core and the
canonical SQLite state live.
"""
