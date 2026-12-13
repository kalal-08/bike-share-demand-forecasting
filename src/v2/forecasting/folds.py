"""Keep origin split membership separate from the maturity of individual labels."""

from dataclasses import dataclass

from src.v2.data.station_history import utc_instant


def hour(value):
    utc_instant(value)
    if value.minute or value.second or value.microsecond:
        raise ValueError('an integer UTC hour is required')
    return value


@dataclass(frozen=True)
class TimeBlock:
    role: str
    start: object
    end: object

    def __post_init__(self):
        if hour(self.start) >= hour(self.end) or self.role not in {'train','validation','calibration','test'}:
            raise ValueError('invalid chronological block')


@dataclass(frozen=True)
class RollingFold:
    name: str
    fit_cutoff: object
    start: object
    end: object

    def __post_init__(self):
        if not self.name or hour(self.fit_cutoff) > hour(self.start) or hour(self.start) >= hour(self.end):
            raise ValueError('invalid rolling cutoff or range')


@dataclass(frozen=True)
class EvaluationPlan:
    blocks: tuple
    folds: tuple
    cohort_cutoff: object

    def __post_init__(self):
        hour(self.cohort_cutoff)
        if (tuple(b.role for b in self.blocks) != ('train','validation','calibration','test')
                or any(a.end > b.start for a,b in zip(self.blocks,self.blocks[1:]))):
            raise ValueError('overlapping or unordered split blocks')
        validation=self.blocks[1]
        if validation.start < self.cohort_cutoff:
            raise ValueError('validation precedes the frozen cohort cutoff')
        cursor=validation.start
        names=set()
        for fold in self.folds:
            if (fold.name in names or fold.start!=cursor or fold.end>validation.end
                    or fold.fit_cutoff<self.cohort_cutoff):
                raise ValueError('invalid fold coverage or cohort cutoff')
            names.add(fold.name);cursor=fold.end
        if cursor!=validation.end:
            raise ValueError('validation fold coverage is incomplete')

    def role(self, origin):
        hour(origin)
        for block in self.blocks:
            if block.start <= origin < block.end:
                return block.role
        raise ValueError('origin outside fixed splits')

    def validation_fold(self, origin):
        return next((f.name for f in self.folds if f.start<=origin<f.end),None)


def literal(value):
    return "'"+str(value).replace("'","''")+"'"


def role_sql(plan):
    return 'CASE '+ ' '.join(f"WHEN origin_utc>={literal(b.start.isoformat())}::TIMESTAMPTZ AND origin_utc<{literal(b.end.isoformat())}::TIMESTAMPTZ THEN {literal(b.role)}" for b in plan.blocks)+" ELSE 'OUTSIDE_SCOPE' END"


def fold_sql(plan):
    return 'CASE '+ ' '.join(f"WHEN origin_utc>={literal(f.start.isoformat())}::TIMESTAMPTZ AND origin_utc<{literal(f.end.isoformat())}::TIMESTAMPTZ THEN {literal(f.name)}" for f in plan.folds)+' ELSE NULL END'


def training_sql(plan, fold_name):
    """Earlier validation observations may enter later expanding fits, never holdout."""
    fold=next(f for f in plan.folds if f.name==fold_name)
    return ("SELECT source_station_id,direction,origin_utc,lead,target_start,target_end,label FROM leads "
        f"WHERE role IN ('train','validation') AND origin_utc>={literal(plan.blocks[0].start.isoformat())}::TIMESTAMPTZ "
        f"AND origin_utc<{literal(fold.fit_cutoff.isoformat())}::TIMESTAMPTZ "
        f"AND target_end<={literal(fold.fit_cutoff.isoformat())}::TIMESTAMPTZ "
        "AND label IS NOT NULL AND feature_eligible")
