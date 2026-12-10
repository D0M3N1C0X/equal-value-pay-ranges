"""The robustness runs start from the model as set and leave config.py as it was."""
import config as C
import model
import robustness


def test_base_row_is_the_model_and_config_is_restored(out):
    before = (dict(C.SPREAD), dict(C.POSITIONING), C.MIN_PROGRESSION, C.UPDATE_YEARS, C.EUR_PLN,
              dict(C.MERIT_BUDGET), list(C.CATCH_UP), model.premium())
    t = robustness.run()
    after = (dict(C.SPREAD), dict(C.POSITIONING), C.MIN_PROGRESSION, C.UPDATE_YEARS, C.EUR_PLN,
             dict(C.MERIT_BUDGET), list(C.CATCH_UP), model.premium())
    assert before == after
    base = t.iloc[0]
    assert base["to_min"] == out["summary"]["to_min"].sum()
    assert base["grades_flagged"] == out["gaps_plan"]["flag_plan"].sum()
    assert len(t) == 1 + 2 * len(robustness.scenarios())


def test_each_driver_moves_the_answer_the_way_it_should(out):
    t = robustness.run().set_index(["driver", "setting"])
    assert t.loc[("Large-employer premium", "high"), "to_min"] > t.loc[("Large-employer premium", "low"), "to_min"]
    assert t.loc[("Range spread", "low"), "to_min"] > t.loc[("Range spread", "high"), "to_min"]
    # the merit budget changes the catch-up, not the static cost of the minimum
    assert t.loc[("Merit budget", "low"), "to_min"] == t.loc[("Merit budget", "high"), "to_min"]
    assert t.loc[("Merit budget", "low"), "catch_up"] > t.loc[("Merit budget", "high"), "catch_up"]
