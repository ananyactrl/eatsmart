import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../theme.dart';
import '../models/health_profile.dart';
import '../services/auth_service.dart';
import 'scanner_screen.dart';
import 'search_screen.dart';
import 'meal_planner_screen.dart';
import 'comprehensive_profile_screen.dart';
import 'server_settings_screen.dart';
import 'welcome_screen.dart';

// ---------------------------------------------------------------------------
// Dashboard (Home tab)
// ---------------------------------------------------------------------------
class DashboardPage extends StatelessWidget {
  const DashboardPage({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 20, 20, 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('EatSmartly',
                style: GoogleFonts.poppins(
                    fontSize: 26, fontWeight: FontWeight.w800, color: AppColors.rose)),
            const SizedBox(height: 4),
            Text('Smarter food choices, one scan at a time.',
                style: GoogleFonts.poppins(fontSize: 13, color: AppColors.muted)),
            const SizedBox(height: 22),
            Row(children: [
              Expanded(
                child: _actionCard(context, 'Scan a product', Icons.qr_code_scanner_rounded,
                    AppColors.cardRose, const ScannerScreen()),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: _actionCard(context, 'Search foods', Icons.search_rounded,
                    AppColors.cardMint, const SearchScreen()),
              ),
            ]),
            const SizedBox(height: 14),
            _actionCard(context, 'Plan your meals', Icons.restaurant_menu_rounded,
                AppColors.cardPeach, const MealPlannerScreen(), wide: true),
            const SizedBox(height: 24),
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(18),
              decoration: BoxDecoration(
                color: AppColors.softYellow,
                borderRadius: BorderRadius.circular(18),
              ),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(children: [
                  const Icon(Icons.tips_and_updates_rounded, color: AppColors.warning, size: 20),
                  const SizedBox(width: 8),
                  Text('Tip of the day',
                      style: GoogleFonts.poppins(fontWeight: FontWeight.w700, color: AppColors.dark)),
                ]),
                const SizedBox(height: 8),
                Text(
                  'Check the first three ingredients on any label — they make up most of what you '
                  'are eating. If sugar or palm oil appears there, enjoy it in moderation.',
                  style: GoogleFonts.poppins(fontSize: 13, color: AppColors.dark, height: 1.4),
                ),
              ]),
            ),
          ],
        ),
      ),
    );
  }

  Widget _actionCard(BuildContext context, String title, IconData icon, Color bg, Widget page,
      {bool wide = false}) {
    return GestureDetector(
      onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => page)),
      child: Container(
        height: wide ? 90 : 120,
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(18)),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Icon(icon, color: AppColors.dark, size: 26),
            Text(title,
                style: GoogleFonts.poppins(
                    fontSize: 14, fontWeight: FontWeight.w700, color: AppColors.dark)),
          ],
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Nutrition tracking — live calculator (BMR / TDEE / calories / macros / BMI)
// ---------------------------------------------------------------------------
class NutritionTrackingPage extends StatefulWidget {
  const NutritionTrackingPage({Key? key}) : super(key: key);
  @override
  State<NutritionTrackingPage> createState() => _NutritionTrackingPageState();
}

class _NutritionTrackingPageState extends State<NutritionTrackingPage> {
  final _ageCtl = TextEditingController(text: '25');
  final _weightCtl = TextEditingController(text: '70');
  final _heightCtl = TextEditingController(text: '175');
  String _gender = 'male';
  String _activity = 'moderate';
  String _goal = 'maintain';
  HealthProfile? _result;
  String? _errorText;

  void _calculate() {
    final age = int.tryParse(_ageCtl.text.trim());
    final weight = double.tryParse(_weightCtl.text.trim());
    final height = double.tryParse(_heightCtl.text.trim());
    if (age == null || weight == null || height == null ||
        age <= 0 || weight <= 0 || height <= 0) {
      setState(() {
        _result = null;
        _errorText = 'Please enter valid positive numbers for age, weight and height.';
      });
      return;
    }
    final p = HealthProfile()
      ..age = age
      ..gender = _gender
      ..weightKg = weight
      ..heightCm = height
      ..activityLevel = _activity
      ..healthGoal = _goal;
    p.calculateTargetCalories(); // also computes BMR, TDEE and macros
    setState(() {
      _errorText = null;
      _result = p;
    });
  }

  @override
  void dispose() {
    _ageCtl.dispose();
    _weightCtl.dispose();
    _heightCtl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 20, 20, 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Nutrition targets',
                style: GoogleFonts.poppins(
                    fontSize: 22, fontWeight: FontWeight.w800, color: AppColors.dark)),
            const SizedBox(height: 4),
            Text('Your daily energy and macro needs.',
                style: GoogleFonts.poppins(fontSize: 13, color: AppColors.muted)),
            const SizedBox(height: 18),
            Row(children: [
              Expanded(child: _numField('Age', _ageCtl)),
              const SizedBox(width: 12),
              Expanded(child: _numField('Weight (kg)', _weightCtl)),
              const SizedBox(width: 12),
              Expanded(child: _numField('Height (cm)', _heightCtl)),
            ]),
            const SizedBox(height: 14),
            _dropdown('Gender', _gender, {'male': 'Male', 'female': 'Female'},
                (v) => setState(() => _gender = v)),
            const SizedBox(height: 14),
            _dropdown('Activity', _activity, {
              'sedentary': 'Sedentary',
              'light': 'Lightly active',
              'moderate': 'Moderately active',
              'active': 'Active',
              'very_active': 'Very active',
            }, (v) => setState(() => _activity = v)),
            const SizedBox(height: 14),
            _dropdown('Goal', _goal, {
              'lose_weight': 'Lose weight',
              'maintain': 'Maintain',
              'build_muscle': 'Build muscle',
              'gain_weight': 'Gain weight',
            }, (v) => setState(() => _goal = v)),
            const SizedBox(height: 18),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.rose,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 14),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                ),
                onPressed: _calculate,
                child: Text('Calculate',
                    style: GoogleFonts.poppins(fontWeight: FontWeight.w700, fontSize: 15)),
              ),
            ),
            if (_errorText != null) ...[
              const SizedBox(height: 14),
              Text(_errorText!,
                  style: GoogleFonts.poppins(color: AppColors.error, fontSize: 13)),
            ],
            if (_result != null) ...[
              const SizedBox(height: 22),
              _resultGrid(_result!),
            ],
          ],
        ),
      ),
    );
  }

  Widget _resultGrid(HealthProfile p) {
    final bmi = p.calculateBMI();
    final cat = p.bmiCategory();
    String n(double? v) => v == null ? '—' : v.round().toString();
    return Column(children: [
      Row(children: [
        Expanded(child: _statCard('BMR', '${n(p.bmrCalories)} kcal', AppColors.cardRose)),
        const SizedBox(width: 12),
        Expanded(child: _statCard('TDEE', '${n(p.tdeeCalories)} kcal', AppColors.cardMint)),
      ]),
      const SizedBox(height: 12),
      Row(children: [
        Expanded(child: _statCard('Target', '${n(p.targetCalories)} kcal', AppColors.cardPeach)),
        const SizedBox(width: 12),
        Expanded(child: _statCard('BMI', bmi == null ? '—' : '$bmi  ($cat)', AppColors.cardLavender)),
      ]),
      const SizedBox(height: 12),
      Container(
        width: double.infinity,
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(color: AppColors.surfaceVariant, borderRadius: BorderRadius.circular(16)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('Daily macros',
              style: GoogleFonts.poppins(fontWeight: FontWeight.w700, color: AppColors.dark)),
          const SizedBox(height: 10),
          _macroRow('Protein', p.targetProteinG, AppColors.rose),
          _macroRow('Carbohydrates', p.targetCarbsG, AppColors.info),
          _macroRow('Fat', p.targetFatG, AppColors.warning),
        ]),
      ),
    ]);
  }

  Widget _macroRow(String label, double? grams, Color color) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(children: [
        Container(width: 10, height: 10, decoration: BoxDecoration(color: color, shape: BoxShape.circle)),
        const SizedBox(width: 10),
        Expanded(child: Text(label, style: GoogleFonts.poppins(fontSize: 13, color: AppColors.dark))),
        Text('${grams == null ? '—' : grams.round()} g',
            style: GoogleFonts.poppins(fontSize: 13, fontWeight: FontWeight.w700, color: AppColors.dark)),
      ]),
    );
  }

  Widget _statCard(String label, String value, Color bg) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(16)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(label, style: GoogleFonts.poppins(fontSize: 12, color: AppColors.muted)),
        const SizedBox(height: 6),
        Text(value,
            style: GoogleFonts.poppins(fontSize: 16, fontWeight: FontWeight.w800, color: AppColors.dark)),
      ]),
    );
  }

  Widget _numField(String label, TextEditingController ctl) {
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(label, style: GoogleFonts.poppins(fontSize: 12, color: AppColors.muted)),
      const SizedBox(height: 6),
      TextField(
        controller: ctl,
        keyboardType: TextInputType.number,
        style: GoogleFonts.poppins(fontSize: 14),
        decoration: InputDecoration(
          isDense: true,
          contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
          filled: true,
          fillColor: Colors.white,
          border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: AppColors.blush)),
          enabledBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(12), borderSide: BorderSide(color: AppColors.blush)),
        ),
      ),
    ]);
  }

  Widget _dropdown(String label, String value, Map<String, String> options, ValueChanged<String> onChanged) {
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(label, style: GoogleFonts.poppins(fontSize: 12, color: AppColors.muted)),
      const SizedBox(height: 6),
      Container(
        padding: const EdgeInsets.symmetric(horizontal: 12),
        decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: AppColors.blush)),
        child: DropdownButtonHideUnderline(
          child: DropdownButton<String>(
            isExpanded: true,
            value: value,
            style: GoogleFonts.poppins(fontSize: 14, color: AppColors.dark),
            items: options.entries
                .map((e) => DropdownMenuItem(value: e.key, child: Text(e.value)))
                .toList(),
            onChanged: (v) => onChanged(v!),
          ),
        ),
      ),
    ]);
  }
}

// ---------------------------------------------------------------------------
// Community — curated healthy-eating tips feed
// ---------------------------------------------------------------------------
class CommunityPage extends StatelessWidget {
  const CommunityPage({Key? key}) : super(key: key);

  static const _tips = [
    ['Read the order of ingredients', 'Ingredients are listed by weight. The first few are what you eat most of.'],
    ['Watch hidden sugars', 'Maltodextrin, dextrose and fruit-juice concentrate are all added sugar.'],
    ['Prefer whole grains', 'Look for "whole wheat" or "whole grain" as the first ingredient in breads and cereals.'],
    ['Mind the serving size', 'Per-100g values let you compare products fairly, regardless of pack size.'],
    ['Less than 5g salt a day', 'Packaged snacks add up quickly — check the salt per 100g.'],
  ];

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 20, 20, 24),
        children: [
          Text('Community',
              style: GoogleFonts.poppins(
                  fontSize: 22, fontWeight: FontWeight.w800, color: AppColors.dark)),
          const SizedBox(height: 4),
          Text('Healthy-eating tips from the EatSmartly team.',
              style: GoogleFonts.poppins(fontSize: 13, color: AppColors.muted)),
          const SizedBox(height: 18),
          ..._tips.map((t) => Container(
                margin: const EdgeInsets.only(bottom: 14),
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                    color: Colors.white,
                    borderRadius: BorderRadius.circular(16),
                    border: Border.all(color: AppColors.blush)),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Row(children: [
                    const Icon(Icons.eco_rounded, color: AppColors.success, size: 18),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(t[0],
                          style: GoogleFonts.poppins(
                              fontWeight: FontWeight.w700, color: AppColors.dark, fontSize: 14)),
                    ),
                  ]),
                  const SizedBox(height: 8),
                  Text(t[1],
                      style: GoogleFonts.poppins(fontSize: 13, color: AppColors.muted, height: 1.4)),
                ]),
              )),
        ],
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Profile — settings and account
// ---------------------------------------------------------------------------
class ProfilePage extends StatelessWidget {
  const ProfilePage({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 20, 20, 24),
        children: [
          Text('Profile',
              style: GoogleFonts.poppins(
                  fontSize: 22, fontWeight: FontWeight.w800, color: AppColors.dark)),
          const SizedBox(height: 18),
          _tile(context, Icons.person_rounded, 'Health profile',
              'Age, goals, allergies and targets', const ComprehensiveProfileScreen()),
          _tile(context, Icons.restaurant_menu_rounded, 'Meal planner',
              'Personalised meal suggestions', const MealPlannerScreen()),
          _tile(context, Icons.dns_rounded, 'Server settings',
              'Configure the backend connection', const ServerSettingsScreen()),
          const SizedBox(height: 10),
          ListTile(
            leading: const Icon(Icons.logout_rounded, color: AppColors.error),
            title: Text('Sign out',
                style: GoogleFonts.poppins(fontWeight: FontWeight.w600, color: AppColors.error)),
            onTap: () async {
              await AuthService().signOut();
              if (context.mounted) {
                Navigator.of(context).pushAndRemoveUntil(
                    MaterialPageRoute(builder: (_) => const WelcomeScreen()), (_) => false);
              }
            },
          ),
        ],
      ),
    );
  }

  Widget _tile(BuildContext context, IconData icon, String title, String subtitle, Widget page) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: AppColors.blush)),
      child: ListTile(
        leading: Container(
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(color: AppColors.blush, borderRadius: BorderRadius.circular(10)),
          child: Icon(icon, color: AppColors.rose, size: 20),
        ),
        title: Text(title, style: GoogleFonts.poppins(fontWeight: FontWeight.w700, color: AppColors.dark)),
        subtitle: Text(subtitle, style: GoogleFonts.poppins(fontSize: 12, color: AppColors.muted)),
        trailing: const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
        onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => page)),
      ),
    );
  }
}
