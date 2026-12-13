"""Keep the skill-trigger eval suite (evals/, run with `claude plugin eval`) in step with the skills."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / 'plugins/flutter-blueprint/evals'
SKILLS = sorted(p.parent.name for p in (ROOT / 'plugins/flutter-blueprint/skills').glob('*/SKILL.md'))
FRONTMATTER = re.compile(r'\A---\n(.*?)\n---\n', re.S)


def frontmatter(path):
    match = FRONTMATTER.match(path.read_text())
    if not match:
        raise AssertionError(f'{path.relative_to(ROOT)}: missing frontmatter')
    return match.group(1)


class EvalSuiteTests(unittest.TestCase):
    def cases(self):
        return sorted(p.parent for p in EVALS.glob('*/prompt.md'))

    def test_every_case_has_a_prompt_and_a_skill_grader(self):
        self.assertTrue(self.cases(), 'no eval cases found')
        for case in self.cases():
            graders = list((case / 'graders').glob('*.md'))
            self.assertTrue(graders, f'{case.name}: no graders')
            for grader in graders:
                self.assertRegex(frontmatter(grader), r'(?m)^type: tool_used$\n^tool: Skill$', grader)

    def test_each_skill_has_positive_cases_and_negatives_name_every_skill(self):
        fired = {}
        for case in self.cases():
            for grader in (case / 'graders').glob('*.md'):
                meta = frontmatter(grader)
                negative = re.search(r'(?m)^max: 0$', meta)
                if negative:
                    self.assertRegex(meta, r'(?m)^min: 0$', f'{case.name}: a negative check needs min: 0')
                    self.assertRegex(meta, r'(?m)^arm: both$', f'{case.name}: a negative check must be scored')
                    for skill in SKILLS:
                        self.assertIn(skill.split('-')[-1], meta, f'{case.name}: negative misses {skill}')
                else:
                    for skill in SKILLS:
                        if skill in meta:
                            fired[skill] = fired.get(skill, 0) + 1
        for skill in SKILLS:
            self.assertGreaterEqual(fired.get(skill, 0), 2, f'{skill} needs at least two trigger cases')
        self.assertTrue(any(re.search(r'(?m)^max: 0$', frontmatter(g))
                            for g in EVALS.glob('*/graders/*.md')), 'no negative trigger case')


if __name__ == '__main__':
    unittest.main()
