import React from 'react';
import { NatureTheme, NatureThemeOption } from '../types';
import './NatureThemeSelector.css';

interface NatureThemeSelectorProps {
  selectedTheme?: string;
  selectedElements: string[];
  onThemeChange: (theme: NatureTheme) => void;
  onElementsChange: (elements: string[]) => void;
}

const NATURE_THEMES: NatureThemeOption[] = [
  {
    id: 'forest',
    name: 'Forest',
    description: 'Embrace the tranquility of woodland environments',
    icon: '🌲',
    colors: {
      primary: '#2d5016',
      secondary: '#5a7c3a',
      accent: '#8fbc5a',
      background: '#f0f5e9',
    },
  },
  {
    id: 'ocean',
    name: 'Ocean',
    description: 'Dive into the depths of marine beauty',
    icon: '🌊',
    colors: {
      primary: '#004e89',
      secondary: '#1a759f',
      accent: '#76c7f3',
      background: '#e8f4f8',
    },
  },
  {
    id: 'mountain',
    name: 'Mountain',
    description: 'Reach new heights with alpine inspiration',
    icon: '⛰️',
    colors: {
      primary: '#4a5859',
      secondary: '#6b7c7d',
      accent: '#a8b5b6',
      background: '#f0f2f2',
    },
  },
  {
    id: 'desert',
    name: 'Desert',
    description: 'Find peace in the warmth of arid landscapes',
    icon: '🏜️',
    colors: {
      primary: '#c1661e',
      secondary: '#d99555',
      accent: '#e8b678',
      background: '#faf4ed',
    },
  },
  {
    id: 'garden',
    name: 'Garden',
    description: 'Bloom with the vibrance of cultivated nature',
    icon: '🌺',
    colors: {
      primary: '#8b2e8f',
      secondary: '#c75fc7',
      accent: '#e89ee8',
      background: '#f9f0f9',
    },
  },
];

const NATURE_ELEMENTS: { [key in NatureTheme]: string[] } = {
  forest: ['Trees', 'Moss', 'Ferns', 'Wildlife', 'Mushrooms', 'Pine Cones'],
  ocean: ['Waves', 'Coral', 'Shells', 'Sand', 'Starfish', 'Seaweed'],
  mountain: ['Peaks', 'Rocks', 'Snow', 'Clouds', 'Eagles', 'Alpine Flowers'],
  desert: ['Cacti', 'Sand Dunes', 'Rocks', 'Succulents', 'Sunset', 'Lizards'],
  garden: ['Flowers', 'Butterflies', 'Bees', 'Vines', 'Bird Bath', 'Herbs'],
};

const NatureThemeSelector: React.FC<NatureThemeSelectorProps> = ({
  selectedTheme,
  selectedElements,
  onThemeChange,
  onElementsChange,
}) => {
  const currentTheme = selectedTheme as NatureTheme | undefined;
  const availableElements = currentTheme ? NATURE_ELEMENTS[currentTheme] : [];

  const handleElementToggle = (element: string) => {
    if (selectedElements.includes(element)) {
      onElementsChange(selectedElements.filter((e) => e !== element));
    } else {
      onElementsChange([...selectedElements, element]);
    }
  };

  return (
    <div className="nature-theme-selector">
      <div className="theme-section">
        <h3>Choose Your Nature Theme</h3>
        <p className="section-description">
          Select a nature theme to personalize your profile with nature-inspired visual elements
        </p>
        <div className="theme-grid">
          {NATURE_THEMES.map((theme) => (
            <div
              key={theme.id}
              className={`theme-card ${selectedTheme === theme.id ? 'selected' : ''}`}
              onClick={() => onThemeChange(theme.id)}
              style={{
                '--theme-primary': theme.colors.primary,
                '--theme-secondary': theme.colors.secondary,
                '--theme-accent': theme.colors.accent,
                '--theme-background': theme.colors.background,
              } as React.CSSProperties}
            >
              <div className="theme-icon">{theme.icon}</div>
              <h4 className="theme-name">{theme.name}</h4>
              <p className="theme-description">{theme.description}</p>
            </div>
          ))}
        </div>
      </div>

      {currentTheme && (
        <div className="elements-section">
          <h3>Select Your Favorite Elements</h3>
          <p className="section-description">
            Choose up to 3 nature elements that resonate with you
          </p>
          <div className="elements-grid">
            {availableElements.map((element) => (
              <button
                key={element}
                type="button"
                className={`element-tag ${selectedElements.includes(element) ? 'selected' : ''}`}
                onClick={() => handleElementToggle(element)}
                disabled={
                  !selectedElements.includes(element) && selectedElements.length >= 3
                }
              >
                {element}
              </button>
            ))}
          </div>
          {selectedElements.length >= 3 && (
            <p className="elements-limit-note">
              You've selected the maximum of 3 elements. Deselect one to choose another.
            </p>
          )}
        </div>
      )}
    </div>
  );
};

export default NatureThemeSelector;
