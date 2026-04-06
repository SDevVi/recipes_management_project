from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout

from .models import Recipe, Review
from .forms import RecipeForm, ReviewForm, RegisterForm, LoginForm


# -------- HOME -------- #
class Home(View):
    def get(self, request):
        return render(request, 'home.html')


# -------- REGISTER -------- #
class Register(View):
    def get(self, request):
        form_instance = RegisterForm()
        return render(request, 'register.html', {'form': form_instance})

    def post(self, request):
        form_instance = RegisterForm(request.POST)
        if form_instance.is_valid():
            user = form_instance.save(commit=False)
            user.set_password(form_instance.cleaned_data['password'])
            user.save()
            messages.success(request, "Account created successfully!")
            return redirect('recipes:login')

        return render(request, 'register.html', {'form': form_instance})


# -------- LOGIN -------- #
class Login(View):
    def get(self, request):
        form_instance = LoginForm()
        return render(request, 'login.html', {'form': form_instance})

    def post(self, request):
        form_instance = LoginForm(request.POST)
        if form_instance.is_valid():
            data = form_instance.cleaned_data
            u = data['username']
            p = data['password']

            user = authenticate(username=u, password=p)
            if user:
                login(request, user)
                # Admin goes to Add Recipe page
                if user.is_superuser:
                    return redirect('recipes:addrecipe')
                # Normal user goes to recipe list
                return redirect('recipes:recipelist')
            else:
                messages.error(request, "Invalid credentials")

        return render(request, 'login.html', {'form': form_instance})


# -------- LOGOUT -------- #
class Logout(View):
    def get(self, request):
        logout(request)
        return redirect('recipes:login')


# -------- ADD RECIPE  -------- #
class AddRecipe(View):
    def get(self, request):
        if request.user.is_authenticated and request.user.is_superuser:
            form_instance = RecipeForm()
            context = {'form': form_instance}
            return render(request, 'addrecipe.html', context)
        messages.error(request, "You do not have permission to access Add Recipe.")
        return redirect('recipes:login')

    def post(self, request):
        if request.user.is_authenticated and request.user.is_superuser:
            form_instance = RecipeForm(request.POST, request.FILES)
            if form_instance.is_valid():
                form_instance.save()
                messages.success(request, "Recipe added successfully!")
                return redirect('recipes:recipelist')
            context = {'form': form_instance}
            return render(request, 'addrecipe.html', context)
        messages.error(request, "You do not have permission to perform this action.")
        return redirect('recipes:login')


# -------- RECIPE LIST  -------- #
class RecipeList(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('recipes:login')
        recipes = Recipe.objects.all()
        return render(request, 'recipelist.html', {'recipes': recipes})


# -------- RECIPE DETAIL & REVIEW  -------- #
class RecipeDetail(View):
    def get(self, request, pk):
        if not request.user.is_authenticated:
            return redirect('recipes:login')

        recipe = Recipe.objects.filter(id=pk).first()
        if not recipe:
            return redirect('recipes:recipelist')

        reviews = Review.objects.filter(recipe=recipe)
        form_instance = None
        if not request.user.is_superuser:
            form_instance = ReviewForm()  # normal user can add review

        return render(request, 'recipedetail.html', {
            'recipe': recipe,
            'reviews': reviews,
            'form': form_instance
        })

    def post(self, request, pk):
        if not request.user.is_authenticated or request.user.is_superuser:
            return redirect('recipes:login')

        recipe = Recipe.objects.filter(id=pk).first()
        if not recipe:
            return redirect('recipes:recipelist')

        form_instance = ReviewForm(request.POST)
        if form_instance.is_valid():
            review = form_instance.save(commit=False)
            review.recipe = recipe
            review.user = request.user
            review.save()

        return redirect('recipes:recipedetail', pk=pk)

# -------- ADD REVIEW  -------- #
class AddReview(View):
    def get(self, request, pk):
        recipe = Recipe.objects.filter(id=pk).first()
        if not recipe:
            return redirect('recipes:recipelist')

        if request.user.is_authenticated and not request.user.is_superuser:
            form_instance = ReviewForm()
            return render(request, 'addreview.html', {'form': form_instance, 'recipe': recipe})
        else:
            messages.error(request, "You must be logged in as a normal user to add a review.")
            return redirect('recipes:login')

    def post(self, request, pk):
        recipe = Recipe.objects.filter(id=pk).first()
        if not recipe:
            return redirect('recipes:recipelist')

        if request.user.is_authenticated and not request.user.is_superuser:
            form_instance = ReviewForm(request.POST)
            if form_instance.is_valid():
                review = form_instance.save(commit=False)
                review.user = request.user
                review.recipe = recipe
                review.save()
                messages.success(request, "Review added successfully!")
                return redirect('recipes:recipedetail', pk=pk)

        messages.error(request, "You must be logged in as a normal user to add a review.")
        return redirect('recipes:login')