import { Routes } from '@angular/router';
import { CompareComponent } from './features/compare/compare.component';
import { ExploreComponent } from './features/explore/explore.component';
import { ForYouComponent } from './features/for-you/for-you.component';
import { HomeComponent } from './features/home/home.component';
import { PreferencesComponent } from './features/preferences/preferences.component';
import { ProductDetailComponent } from './features/product-detail/product-detail.component';
import { QuestionnaireComponent } from './features/questionnaire/questionnaire.component';

export const routes: Routes = [
  { path: '', component: HomeComponent, title: 'TechMatch — Home' },
  { path: 'questionnaire', component: QuestionnaireComponent, title: 'TechMatch — Questionnaire' },
  { path: 'for-you', component: ForYouComponent, title: 'TechMatch — For You' },
  { path: 'explore', component: ExploreComponent, title: 'TechMatch — Explore Catalog' },
  { path: 'products/:id', component: ProductDetailComponent, title: 'TechMatch — Product Details' },
  { path: 'compare', component: CompareComponent, title: 'TechMatch — Compare' },
  { path: 'preferences', component: PreferencesComponent, title: 'TechMatch — Preferences' },
  { path: '**', redirectTo: '' },
];
