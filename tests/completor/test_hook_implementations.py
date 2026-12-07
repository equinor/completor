import importlib
import shutil

import pytest

pytestmark = pytest.mark.ci

EXPECTED_JOBS = {"run_completor"}


@pytest.fixture
def ert_imports():
    try:
        importlib.import_module("ert")
    except ModuleNotFoundError as error:
        if error.name != "ert":
            raise
        pytest.skip("Optional ERT dependency is not installed; install completor[ert] to run these tests.")

    from ert.plugins.plugin_manager import ErtPluginManager  # type: ignore

    from completor.hook_implementations import forward_model_steps

    return ErtPluginManager, forward_model_steps


@pytest.mark.requires_ert
def test_that_installable_fm_steps_work_as_plugins(ert_imports):
    """Test that the forward models are included as ERT plugin."""
    ErtPluginManager, forward_model_steps = ert_imports

    from completor.hook_implementations import RunCompletor

    fms = ErtPluginManager(plugins=[forward_model_steps]).forward_model_steps

    assert RunCompletor in fms
    assert len(fms) == len(EXPECTED_JOBS)


@pytest.mark.requires_ert
def test_hook_implementations(ert_imports):
    """Test hook implementation."""
    ErtPluginManager, forward_model_steps = ert_imports

    pma = ErtPluginManager(plugins=[forward_model_steps])
    installable_fm_step_jobs = [fms().name for fms in pma.forward_model_steps]
    assert set(installable_fm_step_jobs) == set(EXPECTED_JOBS)

    expected_workflow_jobs = {}
    installable_workflow_jobs = pma.get_installable_workflow_jobs()
    for wf_name, wf_location in expected_workflow_jobs.items():
        assert wf_name in installable_workflow_jobs
        assert installable_workflow_jobs[wf_name].endswith(wf_location)

    assert set(installable_workflow_jobs.keys()) == set(expected_workflow_jobs.keys())


@pytest.mark.requires_ert
@pytest.mark.integration
def test_executables(ert_imports):
    """Test executables listed in job configurations exist in $PATH"""
    ErtPluginManager, forward_model_steps = ert_imports

    pma = ErtPluginManager(plugins=[forward_model_steps])
    for fm_step in pma.forward_model_steps:
        # the executable should be equal to the job name, but in lowercase letter
        assert shutil.which(fm_step().executable)


@pytest.mark.requires_ert
def test_hook_implementations_job_docs(ert_imports):
    """Testing hook job docs."""
    ErtPluginManager, forward_model_steps = ert_imports

    pma = ErtPluginManager(plugins=[forward_model_steps])

    for fm_step in pma.forward_model_steps:
        fm_step_doc = fm_step.documentation()
        assert fm_step_doc.description is not None
        assert fm_step_doc.category == "modelling.reservoir"
