from io import BytesIO

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.shortcuts import redirect, render

from PIL import Image

from followers.models import Follow

from .forms import ProfileForm, RegisterForm
from .models import Profile


# =========================================================
# IMAGE RESIZE HELPER
# =========================================================

def _resize_uploaded_image(
    image,
    max_width=1200,
    max_height=1200
):
    """
    Resize uploaded images before saving them.

    Keeps images reasonably sized for the social-media feed.
    """

    if not image:
        return None

    try:
        img = Image.open(image)

        # Convert image to RGB so it can safely be saved as JPEG.
        if img.mode in {"RGBA", "LA", "P"}:
            img = img.convert("RGB")
        elif img.mode != "RGB":
            img = img.convert("RGB")

        # Resize while maintaining aspect ratio.
        img.thumbnail(
            (max_width, max_height),
            Image.Resampling.LANCZOS
        )

        buffer = BytesIO()

        img.save(
            buffer,
            format="JPEG",
            quality=90
        )

        original_name = image.name

        if "." in original_name:
            filename_without_extension = (
                original_name.rsplit(".", 1)[0]
            )
        else:
            filename_without_extension = original_name

        filename = (
            f"{filename_without_extension}.jpg"
        )

        return SimpleUploadedFile(
            name=filename,
            content=buffer.getvalue(),
            content_type="image/jpeg"
        )

    except Exception:
        # If resizing fails, use the original image.
        return image


# =========================================================
# REGISTER
# =========================================================

def register_view(request):
    """
    Register a new user and create an associated profile.
    """

    # Already logged-in users should go to the feed.
    if request.user.is_authenticated:
        return redirect("posts:home")

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            # Make sure every user has a Profile.
            Profile.objects.get_or_create(
                user=user
            )

            messages.success(
                request,
                "Account created successfully. Please log in."
            )

            return redirect("accounts:login")

    else:

        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {
            "form": form
        }
    )


# =========================================================
# LOGIN
# =========================================================

def login_view(request):
    """
    Authenticate the user and log them in.
    """

    # Already logged-in users go directly to feed.
    if request.user.is_authenticated:
        return redirect("posts:home")

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            username = form.cleaned_data.get(
                "username"
            )

            password = form.cleaned_data.get(
                "password"
            )

            user = authenticate(
                username=username,
                password=password
            )

            if user is not None:

                login(
                    request,
                    user
                )

                # Make sure profile exists.
                Profile.objects.get_or_create(
                    user=user
                )

                messages.success(
                    request,
                    "Welcome back!"
                )

                return redirect("posts:home")

    else:

        form = AuthenticationForm()

    return render(
        request,
        "accounts/login.html",
        {
            "form": form
        }
    )


# =========================================================
# LOGOUT
# =========================================================

@login_required(login_url="accounts:login")
def logout_view(request):
    """
    Log the current user out and redirect to login.
    """

    logout(request)

    messages.info(
        request,
        "You have been logged out."
    )

    return redirect("accounts:login")


# =========================================================
# PROFILE
# =========================================================

@login_required(login_url="accounts:login")
def profile_view(request):
    """
    Display and edit the currently logged-in user's profile.

    Also provides follower/following data for the
    Followers and Following popup.
    """

    # Make sure profile exists.
    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    # -----------------------------------------------------
    # UPDATE PROFILE
    # -----------------------------------------------------

    if request.method == "POST":

        form = ProfileForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            uploaded_picture = (
                form.cleaned_data.get(
                    "profile_picture"
                )
            )

            if uploaded_picture:

                resized_picture = (
                    _resize_uploaded_image(
                        uploaded_picture
                    )
                )

                if resized_picture:

                    profile.profile_picture = (
                        resized_picture
                    )

            profile.bio = (
                form.cleaned_data.get("bio")
                or ""
            )

            profile.location = (
                form.cleaned_data.get("location")
                or ""
            )

            profile.save()

            messages.success(
                request,
                "Profile updated successfully."
            )

            return redirect(
                "accounts:profile"
            )

    else:

        form = ProfileForm(
            initial={
                "bio": profile.bio,
                "location": profile.location,
            }
        )

    # -----------------------------------------------------
    # FOLLOWERS
    # -----------------------------------------------------

    follower_relationships = (
        Follow.objects
        .filter(
            following=request.user
        )
        .select_related(
            "follower__profile"
        )
    )

    followers = [
        relationship.follower
        for relationship in follower_relationships
    ]

    # -----------------------------------------------------
    # FOLLOWING
    # -----------------------------------------------------

    following_relationships = (
        Follow.objects
        .filter(
            follower=request.user
        )
        .select_related(
            "following__profile"
        )
    )

    following = [
        relationship.following
        for relationship in following_relationships
    ]

    # -----------------------------------------------------
    # COUNTS
    # -----------------------------------------------------

    follower_count = len(followers)

    following_count = len(following)

    post_count = request.user.posts.count()

    # -----------------------------------------------------
    # RENDER PROFILE
    # -----------------------------------------------------

    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "profile": profile,

            "follower_count": follower_count,
            "following_count": following_count,
            "post_count": post_count,

            # Used by Followers / Following popup.
            "followers": followers,
            "following": following,
        }
    )