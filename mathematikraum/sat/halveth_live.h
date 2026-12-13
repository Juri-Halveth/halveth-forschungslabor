/* Experimental search-loop adapter for Kissat rel-4.0.3.
 * Only the bounded small-instance lane is enabled.
 * Only use via native.py: independent algebra certificate check + DRAT on
 * the augmented original CNF. A plain DRAT file against the unaugmented
 * CNF is not claimed valid. No external variable creation during search.
 */
#include "backtrack.h"
#include "sort.h"
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

static int halveth_live_step(kissat *solver) {
  static unsigned calls;
  if (!getenv("HALVETH_LIVE") || calls >= 4096 || solver->vars > 512 ||
      kissat_checking(solver)) return 0;
  ++calls;
  printf("c HALVETH QUERY %u %llu", solver->level,
         (unsigned long long) solver->statistics.conflicts);
  for (unsigned i = 0; i < solver->vars; ++i) {
    unsigned lit = 2*i;
    int v = solver->values[lit];
    if (!v) continue;
    int e = kissat_export_literal(solver, lit);
    if (e) printf(" %d", v > 0 ? e : -e);
  }
  printf(" 0\n"); fflush(stdout);
  int count;
  if (scanf("%d", &count) != 1) abort();
  if (count == -1) return 0;
  if (count < 0 || count > 512) abort();
  unsigned lits[512], size = (unsigned) count, unit = INVALID_LIT, un = 0;
  bool skip = false;
  for (unsigned i = 0; i < size; ++i) {
    int e;
    if (scanf("%d", &e) != 1 || !e || e == INT_MIN) abort();
    unsigned v = (unsigned) (e < 0 ? -e : e);
    if (v >= SIZE_STACK(solver->import)) { skip = true; continue; }
    import *imp = &PEEK_STACK(solver->import, v);
    if (!imp->imported || imp->eliminated) { skip = true; continue; }
    unsigned l = imp->lit ^ (e < 0);
    if (l >= 2*solver->vars) { skip = true; continue; }
    lits[i] = l;
    if (solver->values[l] > 0) skip = true;
    else if (!solver->values[l]) { ++un; unit = l; }
  }
  if (skip || un > 1) { puts("c HALVETH SKIP"); fflush(stdout); return 0; }
  for (unsigned i = 0; i < size; ++i)
    for (unsigned j = 0; j < i; ++j)
      if ((lits[i] >> 1) == (lits[j] >> 1)) abort();
  printf("c HALVETH ACCEPT %s level=%u size=%u\n", un ? "unit" : "conflict", solver->level, size); fflush(stdout);
  if (!size) {
    if (solver->level) kissat_backtrack_without_updating_phases(solver, 0);
    solver->inconsistent = true;
    ADD_EMPTY_TO_PROOF();
    return 20;
  }
  if (size == 1) {
    if (solver->level) kissat_backtrack_without_updating_phases(solver, 0);
    unsigned l = lits[0];
    if (solver->values[l] < 0) { solver->inconsistent = true; ADD_EMPTY_TO_PROOF(); return 20; }
    if (!solver->values[l]) kissat_learned_unit(solver, l);
    return 1;
  }
  if (!EMPTY_STACK(solver->clause)) abort();
  for (unsigned i = 0; i < size; ++i) PUSH_STACK(solver->clause, lits[i]);
  kissat_sort_literals(solver, size, BEGIN_STACK(solver->clause));
  reference ref = kissat_new_redundant_clause(solver, size);
  CLEAR_STACK(solver->clause);
  if (un) {
    if (size == 2) kissat_assign_binary(solver, unit, lits[0] ^ lits[1] ^ unit);
    else kissat_assign_reference(solver, unit, ref, kissat_dereference_clause(solver, ref));
    return 1;
  }
  INC(conflicts);
  if (!solver->level) { solver->inconsistent = true; ADD_EMPTY_TO_PROOF(); return 20; }
  clause *conflict = size == 2 ? kissat_binary_conflict(solver, lits[0], lits[1]) : kissat_dereference_clause(solver, ref);
  int res = kissat_analyze(solver, conflict);
  return res ? res : 1;
}
