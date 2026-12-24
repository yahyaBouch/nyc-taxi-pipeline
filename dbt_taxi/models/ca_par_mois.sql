select
    date_trunc('month', jour)::date as mois,
    sum(nb_courses) as nb_courses,
    sum(chiffre_affaires) as chiffre_affaires,
    sum(pourboires) as pourboires
from {{ source('taxi', 'gold_resume_journalier') }}
group by 1