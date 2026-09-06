import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth-guard';
import { adminGuard } from './core/guards/admin-guard';

export const routes: Routes = [
  {
    path: '',
    pathMatch: 'full',
    loadComponent: () => import('./features/dashboard/dashboard').then((m) => m.Dashboard),
  },
  {
    path: 'login',
    title: 'Log in',
    loadComponent: () => import('./features/auth/login/login').then((m) => m.Login),
  },
  {
    path: 'register',
    title: 'Join PawConnect',
    loadComponent: () => import('./features/auth/register/register').then((m) => m.Register),
  },
  {
    path: 'forgot-password',
    title: 'Forgot password',
    loadComponent: () =>
      import('./features/auth/forgot-password/forgot-password').then((m) => m.ForgotPassword),
  },
  {
    path: 'reset-password',
    title: 'Reset password',
    loadComponent: () =>
      import('./features/auth/reset-password/reset-password').then((m) => m.ResetPassword),
  },

  {
    path: 'listings/mine',
    title: 'My listings',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/listings/my-listings/my-listings').then((m) => m.MyListings),
  },
  {
    path: 'listings/new',
    title: 'List a pet',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/listings/listing-form/listing-form').then((m) => m.ListingForm),
  },
  {
    path: 'listings/:id/edit',
    title: 'Edit listing',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/listings/listing-form/listing-form').then((m) => m.ListingForm),
  },
  {
    path: 'listings/:id/applications',
    title: 'Listing applications',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/applications/listing-applications/listing-applications').then(
        (m) => m.ListingApplications,
      ),
  },
  {
    path: 'listings/:id',
    title: 'Pet details',
    loadComponent: () =>
      import('./features/listings/listing-detail/listing-detail').then((m) => m.ListingDetail),
  },
  {
    path: 'listings',
    title: 'Adopt a pet',
    loadComponent: () =>
      import('./features/listings/listing-search/listing-search').then((m) => m.ListingSearch),
  },
  {
    path: 'applications/mine',
    title: 'My applications',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/applications/my-applications/my-applications').then(
        (m) => m.MyApplications,
      ),
  },
  {
    path: 'businesses/new',
    title: 'Add business',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/businesses/business-form/business-form').then((m) => m.BusinessForm),
  },
  {
    path: 'businesses/:id/edit',
    title: 'Edit business',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/businesses/business-form/business-form').then((m) => m.BusinessForm),
  },
  {
    path: 'businesses/mine',
    title: 'My businesses',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/businesses/my-businesses/my-businesses').then((m) => m.MyBusinesses),
  },
  {
    path: 'businesses/:id',
    title: 'Business details',
    loadComponent: () =>
      import('./features/businesses/business-detail/business-detail').then((m) => m.BusinessDetail),
  },
  {
    path: 'businesses',
    title: 'Businesses',
    loadComponent: () =>
      import('./features/businesses/business-search/business-search').then((m) => m.BusinessSearch),
  },
  {
    path: 'pets/:id/photos',
    title: 'Manage pet photos',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/pets/pet-photo-manager/pet-photo-manager').then((m) => m.PetPhotoManager),
  },
  {
    path: 'businesses/:id/photos',
    title: 'Manage business photos',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/businesses/business-photo-manager/business-photo-manager').then(
        (m) => m.BusinessPhotoManager,
      ),
  },
  {
    path: 'account',
    title: 'Account',
    canActivate: [authGuard],
    loadComponent: () => import('./features/account/account').then((m) => m.Account),
  },
  {
    path: 'pet-matcher',
    title: 'Find your match',
    canActivate: [authGuard],
    loadComponent: () => import('./features/pet-matcher/pet-matcher').then((m) => m.PetMatcher),
  },
  {
    path: 'admin',
    pathMatch: 'full',
    redirectTo: 'admin/users',
  },
  {
    path: 'admin/users',
    title: 'Admin · Users',
    canActivate: [adminGuard],
    loadComponent: () =>
      import('./features/admin/admin-users/admin-users').then((m) => m.AdminUsers),
  },
  {
    path: 'admin/listings',
    title: 'Admin · Listings',
    canActivate: [adminGuard],
    loadComponent: () =>
      import('./features/admin/admin-listings/admin-listings').then((m) => m.AdminListings),
  },
  {
    path: 'admin/applications',
    title: 'Admin · Applications',
    canActivate: [adminGuard],
    loadComponent: () =>
      import('./features/admin/admin-applications/admin-applications').then(
        (m) => m.AdminApplications,
      ),
  },
  {
    path: 'admin/businesses',
    title: 'Admin · Businesses',
    canActivate: [adminGuard],
    loadComponent: () =>
      import('./features/admin/admin-businesses/admin-businesses').then((m) => m.AdminBusinesses),
  },
  { path: '**', redirectTo: '' },
];
