from build_job import BuildJob
from haul_once_job import HaulOnceJob
from house import BuildingStatus, House, MaterialNeedScope
from job import JobBase, JobPriority
from world_state import State


def get_building_jobs(s: State, b: House) -> list[JobBase]:
    jobs = []
    if b.get_status() != BuildingStatus.CONSTRUCTION:
        return jobs
    
    if b.can_build(10):
        jobs.append(BuildJob(state=s, priority=JobPriority.MID, target_item=b))

    haul_priority = JobPriority.MID
    matls = b.get_matls_for_construction(MaterialNeedScope.URGENT)
    if matls is None:
        haul_priority = JobPriority.LO
    matls = b.get_matls_for_construction(MaterialNeedScope.TOTAL)
    if matls is None:
        return jobs
    
    storage = s.storage
    for resource in matls.keys():
        if storage.get_amount(resource) > 10:
            jobs.append(HaulOnceJob(
                resource, 
                matls[resource], 
                state=s, 
                priority=haul_priority, 
                target_item=b,
            ))

    return jobs