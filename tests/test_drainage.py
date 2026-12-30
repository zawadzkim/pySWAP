import pytest
from pydantic import ValidationError

from pyswap import testcase
from pyswap.components.drainage import DraFile, Flux


def test_swdivd_accepts_swap_values():
    # SWAP reads SWDIVD as 0 (no vertical distribution) or 1 (distribute).
    assert DraFile(dramet=3, swdivd=0).swdivd == 0
    assert DraFile(dramet=3, swdivd=1, cofani=[1.0]).swdivd == 1


def test_swdivd_rejects_two():
    with pytest.raises(ValidationError, match="swdivd"):
        DraFile(dramet=3, swdivd=2)


def _hupselbrook_with_drafile(**dra_updates):
    model = testcase.get("hupselbrook")
    drainage = model.lateraldrainage
    drafile = drainage.drafile.model_copy(update=dra_updates)
    lateral = drainage.model_copy(update={"swdra": 1, "drafile": drafile})
    return model.model_copy(update={"lateraldrainage": lateral})


def test_drafile_ipos_rules_are_validated_on_run():
    # ipos 3 requires khbot and zintf (validation.yaml, DraFile).
    model = _hupselbrook_with_drafile(dramet=2, ipos=3, khbot=None, zintf=None)
    with pytest.raises(ValidationError, match="khbot"):
        model.validate()


def test_drafile_swintfl_rules_are_validated_on_run():
    # swintfl 1 requires cofintflb and expintflb.
    model = _hupselbrook_with_drafile(
        dramet=3, swintfl=1, cofintflb=None, expintflb=None
    )
    with pytest.raises(ValidationError, match="cofintflb"):
        model.validate()


def test_flux_swallo_rule_is_validated_on_run():
    # swallo 1 requires the drain spacing l of that level.
    from pyswap import testcase

    model = testcase.get("simple_test_model")
    drainage = model.lateraldrainage
    fluxes = Flux(drares1=100.0, infres1=100.0, swallo1=1, zbotdr1=-80.0, swdtyp1=1)
    drafile = drainage.drafile.model_copy(update={"fluxes": fluxes})
    lateral = drainage.model_copy(update={"drafile": drafile})
    broken = model.model_copy(update={"lateraldrainage": lateral})
    with pytest.raises(ValidationError, match="l1"):
        broken.validate()

    fluxes_ok = fluxes.model_copy(update={"l1": 15.0})
    drafile_ok = drainage.drafile.model_copy(update={"fluxes": fluxes_ok})
    lateral_ok = drainage.model_copy(update={"drafile": drafile_ok})
    model.model_copy(update={"lateraldrainage": lateral_ok}).validate()


def test_valid_drainage_file_still_validates():
    testcase.get("hupselbrook").validate()
