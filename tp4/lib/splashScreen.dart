import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';
import 'package:tp4/signin.dart';

class SplashScreen extends StatelessWidget {
  const SplashScreen({super.key});

  @override
  Widget build(BuildContext context) {
    Future.delayed(const Duration(seconds: 3), () async {
      Navigator.pushReplacement(
          context, MaterialPageRoute(builder: (context) => Signin()));
    });

    return Scaffold(
        backgroundColor: Colors.grey,
        body: Center(
          child: Lottie.asset('loading.json'),
        ));
  }
}
