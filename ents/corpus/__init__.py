from typing import TYPE_CHECKING

from anyts.utils import make_lazy

if TYPE_CHECKING:
    from .collocations import Collocation, collocations
    from .dispersion import Dispersion, dispersion
    from .keyness import FrequencyReference, Keyword, check_keyness_params, keyness
    from .kwic import Concordance, format_kwic, kwic, print_kwic
    from .stylometry import (
        ZetaScore,
        delta,
        delta_profiles,
        frequency_table,
        function_words_profile,
        kilgarriff_chi2,
        mendenhall_curve,
        mendenhall_distance,
        rolling_delta,
        z_scores,
        zeta,
        zeta_segments,
    )

# The module of every name, imported on first use: kwic loads no pandas
_MODULES = {
    "Collocation": "collocations",
    "Concordance": "kwic",
    "Dispersion": "dispersion",
    "FrequencyReference": "keyness",
    "Keyword": "keyness",
    "ZetaScore": "stylometry",
    "check_keyness_params": "keyness",
    "collocations": "collocations",
    "delta": "stylometry",
    "delta_profiles": "stylometry",
    "dispersion": "dispersion",
    "format_kwic": "kwic",
    "frequency_table": "stylometry",
    "function_words_profile": "stylometry",
    "keyness": "keyness",
    "kilgarriff_chi2": "stylometry",
    "kwic": "kwic",
    "mendenhall_curve": "stylometry",
    "mendenhall_distance": "stylometry",
    "print_kwic": "kwic",
    "rolling_delta": "stylometry",
    "z_scores": "stylometry",
    "zeta": "stylometry",
    "zeta_segments": "stylometry",
}

__all__ = [
    "Collocation",
    "Concordance",
    "Dispersion",
    "FrequencyReference",
    "Keyword",
    "ZetaScore",
    "check_keyness_params",
    "collocations",
    "delta",
    "delta_profiles",
    "dispersion",
    "format_kwic",
    "frequency_table",
    "function_words_profile",
    "keyness",
    "kilgarriff_chi2",
    "kwic",
    "mendenhall_curve",
    "mendenhall_distance",
    "print_kwic",
    "rolling_delta",
    "z_scores",
    "zeta",
    "zeta_segments",
]

make_lazy(__name__, _MODULES)
