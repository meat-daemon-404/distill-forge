"""Unified access to all 100+ curated starter seed tasks and reference CoT solutions."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from typing import Any

from .dataset_gen import CandidateSolution, SeedTask, verify_solution
from .seed_bank_adv_algo_geom import ADV_ALGO_GEOM_SEEDS
from .seed_bank_algo import ALGO_SEEDS
from .seed_bank_algo_bitwise_extra import ALGO_BITWISE_EXTRA_SEEDS
from .seed_bank_async_rca import ASYNC_RCA_SEEDS
from .seed_bank_compilers_regex import COMPILER_REGEX_SEEDS
from .seed_bank_compilers_sec import COMPILERS_SEC_SEEDS
from .seed_bank_dist_ml import DIST_ML_SEEDS
from .seed_bank_dp_algo_adv import DP_ALGO_ADV_SEEDS
from .seed_bank_dp_math import DP_MATH_SEEDS
from .seed_bank_frontend_cli import FRONTEND_CLI_SEEDS
from .seed_bank_graphs_adv import GRAPHS_ADV_SEEDS
from .seed_bank_graphs_trees import GRAPHS_TREES_SEEDS
from .seed_bank_math_prob import MATH_PROB_SEEDS
from .seed_bank_sec_fe_async import SEC_FE_ASYNC_SEEDS
from .seed_bank_sec_sys_patterns import SEC_SYS_PATTERNS_SEEDS
from .seed_bank_sqlite_data import SQLITE_DATA_SEEDS
from .seed_bank_storage_engines import STORAGE_ENGINE_SEEDS
from .seed_bank_strings_ds import STRINGS_DS_SEEDS
from .seed_bank_sys_parsing import SYS_PARSING_SEEDS
from .seed_bank_systems import SYSTEMS_SEEDS
from .seed_bank_wave2_batch2 import WAVE2_BATCH2_SEEDS
from .seed_bank_wave2_batch3 import WAVE2_BATCH3_SEEDS
from .seed_bank_wave2_batch4 import WAVE2_BATCH4_SEEDS
from .seed_bank_wave2_batch5 import WAVE2_BATCH5_SEEDS
from .seed_bank_wave2_batch6 import WAVE2_BATCH6_SEEDS
from .seed_bank_w3_algos_sec_b import W3_ALGOS_SEC_B_SEEDS
from .seed_bank_w3_ast_prop_b import W3_AST_PROP_B_SEEDS
from .seed_bank_w3_ast_static import W3_AST_STATIC_SEEDS
from .seed_bank_w3_compilers_sql_b import W3_COMPILERS_SQL_B_SEEDS
from .seed_bank_w3_crypto import W3_CRYPTO_SEEDS
from .seed_bank_w3_crypto_b import W3_CRYPTO_B_SEEDS
from .seed_bank_w3_final_batch import W3_FINAL_BATCH_SEEDS
from .seed_bank_w3_more_algo_ds import W3_MORE_ALGO_DS_SEEDS
from .seed_bank_w3_more_ml_comp import W3_MORE_ML_COMP_SEEDS
from .seed_bank_w3_more_sys_sec import W3_MORE_SYS_SEC_SEEDS
from .seed_bank_w3_network import W3_NETWORK_SEEDS
from .seed_bank_w3_network_b import W3_NETWORK_B_SEEDS
from .seed_bank_w3_num_autodiff import W3_NUM_AUTODIFF_SEEDS
from .seed_bank_w3_os_sched import W3_OS_SCHED_SEEDS
from .seed_bank_w3_prob_num_b import W3_PROB_NUM_B_SEEDS
from .seed_bank_w3_prob_stats import W3_PROB_STATS_SEEDS
from .seed_bank_w3_proptest_formal import W3_PROPTEST_FORMAL_SEEDS
from .seed_bank_w4_bio_robotics import W4_BIO_ROBOTICS_SEEDS
from .seed_bank_w4_compilers_gfx import W4_COMPILERS_GFX_SEEDS
from .seed_bank_w4_consensus_db import W4_CONSENSUS_DB_SEEDS
from .seed_bank_w4_crypto_dsp import W4_CRYPTO_DSP_SEEDS
from .seed_bank_w4_dsp_extra import W4_DSP_EXTRA_SEEDS
from .seed_bank_wave2_batch7 import WAVE2_BATCH7_SEEDS

CURATED_BANK: list[dict[str, Any]] = (
    ALGO_SEEDS
    + SYSTEMS_SEEDS
    + DP_MATH_SEEDS
    + GRAPHS_TREES_SEEDS
    + STRINGS_DS_SEEDS
    + SYS_PARSING_SEEDS
    + COMPILERS_SEC_SEEDS
    + GRAPHS_ADV_SEEDS
    + MATH_PROB_SEEDS
    + DP_ALGO_ADV_SEEDS
    + SQLITE_DATA_SEEDS
    + ASYNC_RCA_SEEDS
    + FRONTEND_CLI_SEEDS
    + SEC_SYS_PATTERNS_SEEDS
    + ALGO_BITWISE_EXTRA_SEEDS
    + DIST_ML_SEEDS
    + STORAGE_ENGINE_SEEDS
    + COMPILER_REGEX_SEEDS
    + ADV_ALGO_GEOM_SEEDS
    + SEC_FE_ASYNC_SEEDS
    + WAVE2_BATCH2_SEEDS
    + WAVE2_BATCH3_SEEDS
    + WAVE2_BATCH4_SEEDS
    + WAVE2_BATCH5_SEEDS
    + WAVE2_BATCH6_SEEDS
    + WAVE2_BATCH7_SEEDS
    + W3_CRYPTO_SEEDS
    + W3_NETWORK_SEEDS
    + W3_AST_STATIC_SEEDS
    + W3_PROPTEST_FORMAL_SEEDS
    + W3_PROB_STATS_SEEDS
    + W3_NUM_AUTODIFF_SEEDS
    + W3_OS_SCHED_SEEDS
    + W3_CRYPTO_B_SEEDS
    + W3_NETWORK_B_SEEDS
    + W3_AST_PROP_B_SEEDS
    + W3_PROB_NUM_B_SEEDS
    + W3_COMPILERS_SQL_B_SEEDS
    + W3_ALGOS_SEC_B_SEEDS
    + W3_MORE_ALGO_DS_SEEDS
    + W3_MORE_SYS_SEC_SEEDS
    + W3_MORE_ML_COMP_SEEDS
    + W3_FINAL_BATCH_SEEDS
    + W4_CONSENSUS_DB_SEEDS
    + W4_COMPILERS_GFX_SEEDS
    + W4_BIO_ROBOTICS_SEEDS
    + W4_CRYPTO_DSP_SEEDS
    + W4_DSP_EXTRA_SEEDS
)


def get_curated_seed_tasks() -> list[SeedTask]:
    """Return all curated SeedTask definitions (without solutions)."""
    return [
        SeedTask(
            task_id=item["task_id"],
            category=item["category"],
            difficulty=item["difficulty"],
            title=item["title"],
            prompt=item["prompt"],
            entrypoint=item["entrypoint"],
            tests=list(item["tests"]),
            tags=list(item.get("tags", [])),
            reference_complexity=str(item.get("reference_complexity", "")),
        )
        for item in CURATED_BANK
    ]


def build_verified_curated_candidates(*, timeout_s: float = 5.0, max_workers: int = 8) -> list[CandidateSolution]:
    """Run every curated starter CoT solution through the real AST + subprocess verifier."""

    def _verify_one(item: dict[str, Any]) -> CandidateSolution:
        ver = verify_solution(
            item["code"],
            item["entrypoint"],
            list(item["tests"]),
            timeout_s=timeout_s,
        )
        return CandidateSolution(
            task_id=item["task_id"],
            path_id=0,
            persona="algorithms-first",
            category=item["category"],
            difficulty=item["difficulty"],
            title=item["title"],
            prompt=item["prompt"],
            entrypoint=item["entrypoint"],
            reasoning=item["reasoning"],
            code=item["code"],
            tests=list(item["tests"]),
            tags=list(item.get("tags", [])),
            reference_complexity=str(item.get("reference_complexity", "")),
            verification=ver,
            model="curated-verified-seed",
        )

    workers = max(1, min(max_workers, len(CURATED_BANK)))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(_verify_one, CURATED_BANK))
