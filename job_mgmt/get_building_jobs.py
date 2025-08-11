from jobs.build_job import BuildJob
from jobs.haul_once_job import HaulOnceJob
from jobs.job import JobBase, JobPriority
from map_items.house import BuildingStatus, House, MaterialNeedScope
from world_state import State


def get_building_jobs(s: State, b: House) -> list[JobBase]:
    jobs = []
    if b.get_status() != BuildingStatus.BUILDING:
        return jobs

    if b.can_build(10):
        jobs.append(BuildJob(state=s, target_item=b))

    haul_priority = JobPriority.URGENT_HAULING
    matls = b.get_matls_for_construction(MaterialNeedScope.URGENT)
    if matls is None:
        haul_priority = JobPriority.BUSY_WORK
    matls = b.get_matls_for_construction(MaterialNeedScope.TOTAL)
    if matls is None:
        return jobs

    storage = s.storage
    for resource in matls.keys():
        if storage.get_amount(resource) > 10:
            jobs.append(
                HaulOnceJob(
                    resource,
                    matls[resource],
                    state=s,
                    priority=haul_priority,
                    target_item=b,
                )
            )

    return jobs
