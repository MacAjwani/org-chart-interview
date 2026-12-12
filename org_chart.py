"""Employee directory and team size lookup for a single company."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Employee:
    id: int
    name: str
    manager_id: Optional[int]
    department: str
    status: str


@dataclass(frozen=True)
class JobPosting:
    id: int
    title: str
    hiring_manager_id: int
    status: str


# Each employee has one manager except the CEO. Reporting lines form a tree.
EMPLOYEES = [
    Employee(1, "Alice", None, "Executive", "ACTIVE"),
    Employee(2, "Bob", 1, "Engineering", "ACTIVE"),
    Employee(3, "Carol", 1, "Sales", "ACTIVE"),
    Employee(4, "David", 2, "Engineering", "ACTIVE"),
    Employee(5, "Eve", 2, "Engineering", "ON_LEAVE"),
    Employee(6, "Frank", 3, "Sales", "ACTIVE"),
    Employee(7, "Grace", 4, "Engineering", "ACTIVE"),
]

JOB_POSTINGS = [
    JobPosting(101, "Backend Engineer", 2, "OPEN"),
    JobPosting(102, "Account Executive", 3, "OPEN"),
    JobPosting(103, "Engineering Manager", 2, "FILLED"),
    JobPosting(104, "Platform Engineer", 4, "OPEN"),
    JobPosting(105, "Sales Associate", 3, "CLOSED"),
    JobPosting(106, "VP of Marketing", 1, "OPEN"),
]


class EmployeeService:
    def __init__(self, employees):
        self.employees = {employee.id: employee for employee in employees}

    def get_all_employees(self):
        return list(self.employees.values())

    def get_employee_by_id(self, employee_id):
        return self.employees.get(employee_id)

    def get_employees_by_department(self, department):
        return [e for e in self.employees.values() if e.department == department]

    def build_reporting_map(self):
        """Map each manager ID to the IDs of their direct reports."""
        reports = {}
        for employee in self.employees.values():
            if employee.manager_id is not None:
                reports.setdefault(employee.manager_id, []).append(employee.id)
        return reports


class JobPostingService:
    def __init__(self, postings):
        self.postings = list(postings)

    def get_all_postings(self):
        return list(self.postings)

    def get_postings_by_manager(self, manager_id):
        return [p for p in self.postings if p.hiring_manager_id == manager_id]

    def get_open_postings(self):
        return [p for p in self.postings if p.status == "OPEN"]


class EmployeeUtils:
    @staticmethod
    def is_active(employee):
        return employee.status == "ACTIVE"

    @staticmethod
    def counts_toward_headcount(employee):
        return employee.status in {"ACTIVE", "ON_LEAVE"}


class OrganizationService:
    def __init__(self, employee_service, job_service):
        self.employee_service = employee_service
        self.job_service = job_service

    def get_direct_reports(self, manager_id):
        reports = []
        for employee in self.employee_service.get_all_employees():
            if employee.manager_id == manager_id:
                reports.append(employee)
        return reports

    def get_all_reports(self, manager_id):
        """Return all direct and indirect reports, excluding the manager."""
        reports = []
        for employee in self.get_direct_reports(manager_id):
            reports.append(employee)
            reports.extend(self.get_all_reports(employee.id))
        return reports

    def get_team_size(self, manager_id):
        reports = self.get_all_reports(manager_id)
        return sum(
            1 for employee in reports
            if EmployeeUtils.counts_toward_headcount(employee)
        )


def run_tests():
    employees = EmployeeService(EMPLOYEES)
    jobs = JobPostingService(JOB_POSTINGS)
    org = OrganizationService(employees, jobs)

    assert sorted(e.id for e in org.get_direct_reports(2)) == [4, 5]
    assert sorted(e.id for e in org.get_all_reports(2)) == [4, 5, 7]
    assert org.get_all_reports(7) == []

    eve = employees.get_employee_by_id(5)
    assert not EmployeeUtils.is_active(eve)
    assert EmployeeUtils.counts_toward_headcount(eve)

    assert org.get_team_size(1) == 6
    assert org.get_team_size(2) == 3
    assert org.get_team_size(4) == 1
    assert org.get_team_size(7) == 0
    print("All tests passed.")


if __name__ == "__main__":
    run_tests()
