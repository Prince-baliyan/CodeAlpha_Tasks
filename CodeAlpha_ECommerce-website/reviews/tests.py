from django.test import TestCase

from .forms import ReviewForm


class ReviewFormTests(TestCase):
    def test_review_form_exposes_fixed_rating_choices(self):
        form = ReviewForm()
        self.assertEqual(form.fields['rating'].choices[0], ('5', '★★★★★ (5)'))
        self.assertEqual(form.fields['rating'].choices[1], ('4', '★★★★☆ (4)'))
        self.assertEqual(form.fields['rating'].choices[2], ('3', '★★★☆☆ (3)'))
        self.assertEqual(form.fields['rating'].choices[3], ('2', '★★☆☆☆ (2)'))
        self.assertEqual(form.fields['rating'].choices[4], ('1', '★☆☆☆☆ (1)'))
