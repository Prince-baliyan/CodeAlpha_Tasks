from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    RATING_CHOICES = [
        ('5', '★★★★★ (5)'),
        ('4', '★★★★☆ (4)'),
        ('3', '★★★☆☆ (3)'),
        ('2', '★★☆☆☆ (2)'),
        ('1', '★☆☆☆☆ (1)'),
    ]
    rating = forms.ChoiceField(choices=RATING_CHOICES, widget=forms.Select(attrs={'class': 'form-select', 'aria-label': 'Choose a rating'}))
    class Meta:
        model = Review
        fields = ('rating', 'title', 'comment')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'What stood out?'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Share your experience with this product.'}),
        }

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 3:
            raise forms.ValidationError('Please enter a title with at least 3 characters.')
        return title

    def clean_comment(self):
        comment = self.cleaned_data.get('comment', '').strip()
        if len(comment) < 10:
            raise forms.ValidationError('Please share a bit more detail so your review is helpful.')
        return comment
